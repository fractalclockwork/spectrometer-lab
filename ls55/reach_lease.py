"""Exclusive reach lease for a serial path (host-side flock).

Keeps the gateway thin: this is only mutual exclusion around who may open
``/tmp/ls55-bridge`` or a local by-id node from the Dev-Host. Protocol and
busy handling stay in ``LS55Service``.
"""

from __future__ import annotations

import os
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Optional

DEFAULT_LOCK_PATH = Path("/tmp/ls55-reach.lock")


@dataclass
class ReachLease:
    """Held flock on ``lock_path`` (process-scoped)."""

    lock_path: Path
    fd: int
    blocking: bool

    def release(self) -> None:
        if self.fd < 0:
            return
        try:
            import fcntl

            fcntl.flock(self.fd, fcntl.LOCK_UN)
        finally:
            try:
                os.close(self.fd)
            except OSError:
                pass
            self.fd = -1


def acquire_reach_lease(
    lock_path: Path | str = DEFAULT_LOCK_PATH,
    *,
    blocking: bool = True,
    timeout_s: Optional[float] = None,
) -> ReachLease:
    """
    Acquire an exclusive flock on ``lock_path``.

    ``blocking=True`` waits until the lock is free (optional ``timeout_s``).
    ``blocking=False`` raises ``BlockingIOError`` if another holder exists.
    """
    import fcntl
    import time

    path = Path(lock_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_RDWR | os.O_CREAT, 0o644)
    flags = fcntl.LOCK_EX if blocking else (fcntl.LOCK_EX | fcntl.LOCK_NB)

    if not blocking:
        try:
            fcntl.flock(fd, flags)
        except BlockingIOError:
            os.close(fd)
            raise
        return ReachLease(lock_path=path, fd=fd, blocking=False)

    if timeout_s is None:
        fcntl.flock(fd, fcntl.LOCK_EX)
        return ReachLease(lock_path=path, fd=fd, blocking=True)

    deadline = time.monotonic() + float(timeout_s)
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return ReachLease(lock_path=path, fd=fd, blocking=True)
        except BlockingIOError:
            if time.monotonic() >= deadline:
                os.close(fd)
                raise TimeoutError(
                    f"reach lease timeout after {timeout_s}s: {path}"
                ) from None
            time.sleep(0.1)


@contextmanager
def reach_lease(
    lock_path: Path | str = DEFAULT_LOCK_PATH,
    *,
    blocking: bool = True,
    timeout_s: Optional[float] = None,
) -> Iterator[ReachLease]:
    """Context manager around ``acquire_reach_lease`` / ``release``."""
    lease = acquire_reach_lease(
        lock_path, blocking=blocking, timeout_s=timeout_s
    )
    try:
        yield lease
    finally:
        lease.release()
