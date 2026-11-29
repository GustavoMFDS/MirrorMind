"""Replay a frozen six-axis P3-F trajectory through the repository implementation.

Run explicitly: python examples/m1_census_joint_pool_replay.py
This is a synthetic reference comparison, not the full 72-path P3-F report.
"""

from hashlib import sha256
from time import perf_counter

from mirrormind.domains.retail.census_joint_sequence import run_joint_sequence

SEED = 450111
EXPECTED = {
    48: "2e791b52c9041a6fdf77d277e4c0375666ff8dbbe119f4d4897165e937cb604e",
    56: "ad1cc9f80e30d576cb1ab07a2e5b9d368f3f61ec91d6b944311550baeeba7acb",
    72: "54535567500f549fadf2196e199cbfc9f73b26015f3ae8a850a42d789ae2195e",
    96: "7ed6186c21d206a1b356755d8ea905a017ad84ea6944d78cdb087fbae454dc04",
}


def draw(t: int, a: int) -> int:
    return sha256(f"p3b-v1:{SEED}:{t}:{a}".encode()).digest()[0] % 4


def main() -> None:
    history = [tuple(1 if draw(0, a) < 2 else -1 for a in range(6))]
    for t in range(1, 96):
        prev = history[-1]
        flip = 1 if draw(t, 0) < 3 else -1
        history.append(tuple(prev[a] * prev[(a + 2) % 6] * flip for a in range(6)))
    start = perf_counter()
    result = run_joint_sequence(tuple(history))
    if len(result.steps) != 49 or result.steps[-1].observed is not None:
        raise RuntimeError("unexpected chronological sequence")
    for step in result.steps:
        if step.target_index not in EXPECTED:
            continue
        laws = step.pools[0].laws + tuple(pool.pmf for pool in step.pools)
        raw = ",".join(f"{v:.9f}" for law in laws for _, v in law).encode()
        digest = sha256(raw).hexdigest()
        if digest != EXPECTED[step.target_index]:
            raise RuntimeError(f"reference mismatch at {step.target_index}: {digest}")
        print(f"target={step.target_index} updates={step.pools[0].state.updates} MATCH {digest}")
    print(f"REPLAY MATCH: 49 issuances, 48 updates, 1792 compared masses; {perf_counter()-start:.3f}s")


if __name__ == "__main__":
    main()
