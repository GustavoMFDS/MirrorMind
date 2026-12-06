"""HCS collector boundary and event classification fixtures."""
from dataclasses import replace

import pytest
from test_b06_direct_generation import BASE, fence, window
from test_b06_direct_image import plan

from scripts import prepare_b06_direct_generation as gen
from scripts import prepare_b06_direct_hcs as hcs
from scripts import prepare_b06_direct_image as direct

VM = "00000000-0000-0000-0000-000000000001"
OTHER = "00000000-0000-0000-0000-000000000002"
CURSOR = hcs.Cursor(11134, "a"*64)


def event(record, vm=OTHER, **kw):
    return {"record": record, "id": 2007, "provider": hcs.PROVIDER, "channel": hcs.CHANNEL, "vm": vm,
                "result": "0x00000000", "request": "", "resource": "", "sha256": "a"*64} | kw


def raw(rows=()):
    return {"schema": 1, "channel": hcs.CHANNEL, "provider": hcs.PROVIDER, "vm": VM, "oldest_before": 1,
                "oldest_after": 1, "anchor": event(11134), "latest": rows[-1] if rows else event(11134),
                "records": list(rows), "elapsed_ns": 1, "enabled": True}


def test_empty_and_unrelated_windows():
    assert hcs.normalize(raw(), CURSOR, VM) == (CURSOR, ())
    tail, events = hcs.normalize(raw([event(11135)]), CURSOR, VM)
    assert tail.record == 11135 and events == (gen.Event(11135, "unrelated"),)


@pytest.mark.parametrize("change", [
    {"enabled": False}, {"oldest_after": 11135}, {"elapsed_ns": 3000000001},
    {"anchor": event(11134, sha256="b"*64)}, {"latest": event(11135)},
    {"records": [event(11136)], "latest": event(11135)},
    {"records": [event(11135, provider="other")], "latest": event(11135)},
    {"records": [event(11135)], "latest": event(11135, sha256="b"*64)},
])
def test_invalid_windows(change):
    with pytest.raises(ValueError):
        hcs.normalize(raw() | change, CURSOR, VM)


@pytest.mark.parametrize("row,classification", [
    (event(11135, VM, request="Remove", resource="VirtualMachine/Devices/Scsi/0/Attachments/3"), "detach"),
    (event(11135, VM, request="Add", resource="VirtualMachine/Devices/Scsi/0/Attachments/3"), "attach"),
    (event(11135, VM, id=2008), "target_vm_event"),
    (event(11135, ""), "unknown"),
])
def test_conservative_classification(row, classification):
    assert hcs.normalize(raw([row]), CURSOR, VM)[1] == (gen.Event(11135, classification),)


def test_real_shaped_detach_is_sticky():
    generation = replace(BASE, vm=direct._hash(VM))
    f = gen.GenerationFence(plan(), generation, CURSOR.record, 0, shared_host_volume=False)
    data = raw([event(11135, VM, request="Remove", resource="VirtualMachine/Devices/Scsi/0/Attachments/3")])
    w = window(generation=generation, cursor_after=11135, events=(gen.Event(11135, "detach"),))
    with pytest.raises(ValueError, match="reconciliation"):
        hcs.apply(f, data, CURSOR, VM, w, 1)
    with pytest.raises(ValueError, match="reconciliation"):
        f.observe(window(generation=generation), 2)


def test_wrong_binding_terminal_refusal():
    f = fence()
    with pytest.raises(ValueError, match="binding"):
        hcs.apply(f, raw(), CURSOR, VM, window(), 1)
    assert f.failure and f.windows == 0
