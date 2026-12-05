"""Read-only daemon/guest adapter, explicitly gated against WSL wake races.

No mutation or operational Sample. A running-state check is not a lease.
"""
from __future__ import annotations

import hashlib
import json
import re
import stat
import time
from pathlib import Path
from time import monotonic_ns as _timing_clock

from scripts import prepare_b06_direct_cursor as cur
from scripts import prepare_b06_direct_endpoint as endpoint
from scripts import prepare_b06_direct_executor as exe
from scripts import prepare_b06_direct_generation as gen
from scripts import prepare_b06_direct_hcs as hcs
from scripts import prepare_b06_direct_image as direct
from scripts import prepare_b06_direct_profile as prof
from scripts import prepare_b06_direct_supervisor as sup
from scripts.validate_b06_build_context import _checked_stat

WSL = Path(r"C:\Windows\System32\wsl.exe")
DOCKER_EXE = Path(r"C:\Program Files\Docker\Docker\resources\bin\docker.exe")
INFO_KEYS = ("ID", "OSType", "DockerRootDir", "ServerVersion", "Driver", "CgroupVersion")
GUEST = b"""set -eu
pid=''
for p in /proc/[0-9]*; do
    if [ -r "$p/comm" ]; then
        IFS= read -r n < "$p/comm" || continue
        if [ "$n" = dockerd ]; then
            [ -z "$pid" ] || exit 2
            pid="$p"
        fi
    fi
done
[ -n "$pid" ] || exit 3
printf 'PID='; basename "$pid"
printf 'START='; awk '{print $22}' "$pid/stat"
rows=$(df -Pk "$pid/root/var/lib/docker" "$pid/root/var/lib/containerd")
dev=$(printf '%s\\n' "$rows" | awk 'NR==2{print $1}')
case "$dev" in /dev/sd[a-z]*) ;; *) exit 4;; esac
printf 'DEVICE='; readlink -f "/sys/class/block/${dev##*/}/device"
printf 'WWID='; cat "/sys/class/block/${dev##*/}/device/wwid"
printf '%s\\n' "$rows"
"""


def _system_digest(path):
    # System binaries may be hard-linked by Windows servicing, unlike custody files.
    for parent in path.parents:
        _checked_stat(parent, directory=True)
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or getattr(before, "st_file_attributes", 0) & 1024:
        raise ValueError("invalid system executable")
    if not 0 < before.st_size <= 128 * 1024 * 1024:
        raise ValueError("system executable bound")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        size = 0
        while chunk := stream.read(65536):
            size += len(chunk)
            if size > before.st_size:
                raise ValueError("system executable grew")
            digest.update(chunk)
    after = path.lstat()
    if size != before.st_size or (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError("system executable drift")
    return digest.hexdigest()


def running(data):
    if type(data) is not bytes or len(data) > 16384 or len(data) % 2:
        raise ValueError("WSL listing bound or encoding")
    names = data.decode("utf-16-le").removeprefix("\ufeff").splitlines()
    if any(not n or n != n.strip() or any(ord(c) < 32 for c in n) for n in names):
        raise ValueError("invalid WSL distribution name")
    if len(names) != len(set(names)):
        raise ValueError("duplicate WSL distribution")
    return "docker-desktop" in names


def passive_state(deadline, wsl_sha256, *, clock=time.monotonic_ns):
    direct._hex(wsl_sha256, 64)
    if _system_digest(WSL) != wsl_sha256:
        raise ValueError("WSL executable hash mismatch")
    result = exe._bounded_process((str(WSL), "--list", "--running", "--quiet"), b"",
                                  seconds=sup._remaining(deadline, clock), stdout_limit=16384)
    sup._remaining(deadline, clock)
    if result.stderr or _system_digest(WSL) != wsl_sha256:
        raise ValueError("WSL listing error or executable drift")
    value = running(result.stdout)
    sup._remaining(deadline, clock)
    return value


def decode_daemon(data):
    if type(data) is not bytes or not 0 < len(data) <= 8192:
        raise ValueError("daemon output bound")
    fields = data.decode("utf-8").strip().split("|")
    if len(fields) != len(INFO_KEYS):
        raise ValueError("daemon field count")
    values = [json.loads(field) for field in fields]
    if any(type(v) is not str or not 0 < len(v) <= 128 for v in values):
        raise ValueError("daemon field type")
    result = dict(zip(INFO_KEYS, values, strict=True))
    if (not hcs.UUID.fullmatch(result["ID"]) or result["OSType"] != "linux"
            or result["DockerRootDir"] != "/var/lib/docker"
            or result["Driver"] != "overlayfs" or result["CgroupVersion"] != "2"):
        raise ValueError("daemon identity or storage mode refused")
    return result


def decode_guest(data, controller):
    if type(data) is not bytes or not 0 < len(data) <= 8192:
        raise ValueError("guest output bound")
    if type(controller) is not str or not hcs.UUID.fullmatch(controller):
        raise ValueError("invalid controller")
    lines = data.decode("utf-8").splitlines()
    if len(lines) != 7:
        raise ValueError("guest observation inventory")
    markers = {}
    for key, line in zip(("PID", "START", "DEVICE", "WWID"), lines[:4], strict=True):
        if not line.startswith(key + "="):
            raise ValueError("guest marker sequence")
        markers[key] = line[len(key)+1:]
    if any(not re.fullmatch(r"[1-9][0-9]{0,18}", markers[k]) for k in ("PID", "START")):
        raise ValueError("guest process epoch")
    if not re.fullmatch(r"/sys/devices/[\w/.:+-]+", markers["DEVICE"]) or (
            "/" + controller + "/" not in markers["DEVICE"] or not markers["DEVICE"].endswith("/0:0:0:3")):
        raise ValueError("guest SCSI identity")
    if not re.fullmatch(r"(naa\.)?[0-9a-f]{32}", markers["WWID"]):
        raise ValueError("guest device identifier")
    if lines[4].split() != ["Filesystem", "1024-blocks", "Used", "Available", "Capacity", "Mounted", "on"]:
        raise ValueError("guest df header")
    rows = [line.split() for line in lines[5:]]
    if any(len(row) != 6 or not re.fullmatch(r"/dev/sd[a-z]+", row[0])
           or row[5] != "/mnt/docker-desktop-disk" for row in rows) or rows[0][0] != rows[1][0]:
        raise ValueError("guest filesystem mismatch")
    for row in rows:
        if any(not re.fullmatch(r"[0-9]{1,16}", v) for v in row[1:4]) or not re.fullmatch(r"[0-9]{1,3}%", row[4]):
            raise ValueError("invalid guest counters")
        total, used, free = map(int, row[1:4])
        if total == 0 or used + free > total or int(row[4][:-1]) > 100:
            raise ValueError("inconsistent guest counters")
    return markers, min(int(row[3])*1024 for row in rows)


def reconcile(expected, vm, controller, attachment, daemon, guest, host):
    """Bind observed generation and capacity; historical anchor supplied by caller."""
    if type(expected) is not gen.Generation:
        raise ValueError("expected generation required")
    if host["host_capacity_screen"] != "NO_LISTED_DEFICIT":
        raise ValueError("host capacity refused")
    markers, free = decode_guest(guest, controller)
    d = decode_daemon(daemon)
    def identity(row):
        return direct._hash({k: row[k] for k in ("path", "volume", "device", "inode")})
    rows = host["observations"]
    observed = gen.Generation(direct._hash(d["ID"]), direct._hash(vm), direct._hash(controller),
                              direct._hash([markers["DEVICE"], markers["WWID"]]),
                              direct._hash([markers["PID"], markers["START"]]),
                              identity(rows[2]), identity(rows[3]), attachment)
    observed.validate()
    if observed != expected:
        raise ValueError("observed generation changed")
    return cur.Metrics(observed, host["backing_available"], host["export_available"], free)


def measure(profile, expected, vm, controller, attachment, backing, export, wsl_sha256, deadline,
            *, expected_endpoint=None, wake_race_accepted=False, clock=time.monotonic_ns, host_worker=None, endpoint_worker=None, wsl_worker=None,
            timings=None):
    """Explicitly scoped read-only dispatch, not a guarantee of no WSL wake.

    A caller must obtain separate owner approval for the race. This boolean is
    not an authorization system. No automatic retries or mutating commands.
    Optional timings must be an empty list owned by this invocation. Stage
    return is not acceptance; only the original checks and deadline decide.
    """
    # Diagnostics are caller-owned and opt-in; no arbitrary observer callback.
    if timings is not None and (type(timings) is not list or timings):
        raise ValueError("an empty timing list is required")
    if type(profile) is not prof.IsolatedClient or type(expected) is not gen.Generation:
        raise ValueError("invalid metric binding")
    expected.validate()
    if host_worker is not None:
        from scripts.prepare_b06_direct_host_worker import HostWorker
        if type(host_worker) is not HostWorker:
            raise ValueError("exact host worker required")
        if (host_worker.plan, host_worker.backing, host_worker.export) != (profile.plan, backing, export):
            raise ValueError("host worker binding mismatch")

    if wsl_worker is not None:
        from scripts.prepare_b06_direct_wsl_worker import WslWorker
        if type(wsl_worker) is not WslWorker or wsl_worker.wsl_sha256 != wsl_sha256:
            raise ValueError("exact bound WSL worker required")

    def timed(stage, call):
        if timings is None:
            return call()
        start = _timing_clock()
        returned = False
        try:
            result = call()
            returned = True
            return result
        finally:
            timings.append({"stage": stage, "elapsed_ns": _timing_clock() - start,
                            "returned": returned})

    def query(stage, call):
        try:
            return timed(stage, call)
        except exe.TransportRefusal as exc:
            raise exe.TransportRefusal(f"{stage}: {exc}") from exc

    def running_at(stage):
        return query(stage, lambda: passive_state(deadline, wsl_sha256, clock=clock)
                     if wsl_worker is None else wsl_worker.read(wsl_sha256, deadline))

    if not running_at("initial WSL state"):
        raise ValueError("WSL stopped; no daemon or guest dispatch")
    if wake_race_accepted is not True:
        raise ValueError("separate wake-race approval required")
    if profile.executable != DOCKER_EXE:
        raise ValueError("fixed Docker executable required")
    if type(expected_endpoint) is not endpoint.Endpoint:
        raise ValueError("expected endpoint epoch required")
    expected_endpoint.validate()
    if endpoint_worker is not None:
        from scripts.prepare_b06_direct_endpoint_worker import EndpointWorker
        if type(endpoint_worker) is not EndpointWorker:
            raise ValueError("exact endpoint worker required")
        endpoint.compare(expected_endpoint, endpoint_worker.expected)
    timed("initial profile", profile.verify_fixture_binding)
    def attest(stage):
        if not running_at(stage + " WSL state"):
            raise ValueError("WSL stopped before endpoint observation")
        actual = query(stage + " endpoint", lambda:
                       endpoint.read(expected_endpoint.sha256, deadline, clock=clock)
                       if endpoint_worker is None else endpoint_worker.read(
                           expected_endpoint, deadline, wake_race_accepted=wake_race_accepted))
        endpoint.compare(expected_endpoint, actual)

    attest("initial")
    argv = (str(profile.executable), "--config", str(profile.root / "config"), "--context",
            "desktop-linux", "info", "--format", "|".join("{{json ." + key + "}}" for key in INFO_KEYS))
    def info(stage):
        if not running_at(stage + " WSL state"):
            raise ValueError("WSL stopped before daemon query")
        attest(stage + " before")
        result = query(stage + " daemon", lambda: exe._bounded_process(
            argv, b"", seconds=sup._remaining(deadline, clock),
            stdout_limit=8192, cwd=profile.root / "work", env=profile.environment()))
        if result.stderr:
            raise ValueError("daemon query error output")
        attest(stage + " after")
        return result.stdout
    first = info("first")
    timed("first daemon decode", lambda: decode_daemon(first))
    if not running_at("guest WSL state"):
        raise ValueError("WSL stopped before guest query")
    guest = query("guest", lambda: exe._bounded_process(
        (str(WSL), "-d", "docker-desktop", "-u", "root", "--", "sh", "-s"),
        GUEST, seconds=sup._remaining(deadline, clock), stdout_limit=8192, direct_launch=True, await_job_exit=True))
    if guest.stderr:
        raise ValueError("guest query error output")
    host = query("host", lambda: sup.read_host(profile.plan, backing, export, deadline, clock=clock)
                 if host_worker is None else host_worker.read(profile.plan, backing, export, deadline))
    second = info("second")
    if not timed("daemon comparison", lambda: decode_daemon(first) == decode_daemon(second)):
        raise ValueError("daemon changed during acquisition")
    timed("final profile", profile.verify_fixture_binding)
    if not running_at("final WSL state"):
        raise ValueError("WSL stopped after acquisition")
    attest("final")
    metrics = timed("reconcile", lambda: reconcile(expected, vm, controller, attachment,
                                                  first, guest.stdout, host))
    sup._remaining(deadline, clock)
    return cur.Metrics(metrics.generation, metrics.backing_free, metrics.export_free,
                       metrics.guest_free, expected_endpoint.digest)
