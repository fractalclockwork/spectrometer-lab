"""Host-side reach lease (flock) tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from ls55.reach_lease import acquire_reach_lease, reach_lease


def test_reach_lease_exclusive(tmp_path: Path) -> None:
    lock = tmp_path / "ls55-reach.lock"
    with reach_lease(lock) as a:
        assert a.fd >= 0
        with pytest.raises(BlockingIOError):
            acquire_reach_lease(lock, blocking=False)
    # After release, nonblocking acquire succeeds.
    b = acquire_reach_lease(lock, blocking=False)
    b.release()


def test_reach_lease_timeout(tmp_path: Path) -> None:
    lock = tmp_path / "ls55-reach.lock"
    held = acquire_reach_lease(lock, blocking=True)
    try:
        with pytest.raises(TimeoutError):
            acquire_reach_lease(lock, blocking=True, timeout_s=0.2)
    finally:
        held.release()
