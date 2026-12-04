#!/usr/bin/env python3
"""Run a command while holding the LS 55 reach lease (host-side flock).

Use around Dev-Host campaigns that open ``/tmp/ls55-bridge`` or a local
by-id port so two sessions cannot race. Prefer a long-lived ``LS55Service``
(dashboard) for production serialization; this wrapper is for CLI scripts.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ls55.reach_lease import DEFAULT_LOCK_PATH, reach_lease


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Hold exclusive reach lease, then exec a command."
    )
    parser.add_argument(
        "--lock",
        type=Path,
        default=DEFAULT_LOCK_PATH,
        help=f"flock path (default {DEFAULT_LOCK_PATH})",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=None,
        help="Seconds to wait for the lease (default: wait forever)",
    )
    parser.add_argument(
        "--nonblock",
        action="store_true",
        help="Fail immediately if the lease is held",
    )
    parser.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        help="Command after --  e.g. -- uv run python scripts/kill_xe.py --port /tmp/ls55-bridge",
    )
    args = parser.parse_args(argv)

    cmd = list(args.command)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        print("Refusing: pass a command after --", file=sys.stderr)
        return 2

    try:
        with reach_lease(
            args.lock,
            blocking=not args.nonblock,
            timeout_s=args.timeout,
        ) as lease:
            print(f"reach_lease={lease.lock_path} pid={os.getpid()}", file=sys.stderr)
            return subprocess.call(cmd)
    except BlockingIOError:
        print(f"Refusing: reach lease busy: {args.lock}", file=sys.stderr)
        return 3
    except TimeoutError as exc:
        print(f"Refusing: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
