#!/usr/bin/env python3
"""Long-lived LS55Service HTTP IOP with optional reach lease + auto-connect.

Preferred campaign entry: one process owns the serial path and serializes all
commands. Dev-Host or remote clients talk HTTP (:8055). On cede-pi, omit the
bridge and pass the Prolific by-id as ``--port``.
"""

from __future__ import annotations

import argparse
import atexit
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ls55.reach_lease import DEFAULT_LOCK_PATH, acquire_reach_lease


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Start LS55Service + operator HTTP console under an exclusive "
            "reach lease (optional). Auto-connect to --port when gates pass."
        )
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--http-port", type=int, default=8055)
    parser.add_argument(
        "--port",
        default=None,
        help="Serial path (Prolific by-id on Pi, or /tmp/ls55-bridge on Dev-Host)",
    )
    parser.add_argument(
        "--fixture",
        default=None,
        help="Offline fixture name under tests/fixtures",
    )
    parser.add_argument("--gate-a-pass", action="store_true")
    parser.add_argument("--compartment-closed", action="store_true")
    parser.add_argument(
        "--clear-busy",
        action="store_true",
        help="On Connect: $AB then rediscover if instrument returns 0110",
    )
    parser.add_argument(
        "--busy-wait",
        type=float,
        default=30.0,
        help="Seconds to wait for 0110 to clear before failing Connect (0=disable)",
    )
    parser.add_argument(
        "--link-retries",
        type=int,
        default=2,
        help="Retries on empty-read / link timeout during Connect discover",
    )
    parser.add_argument(
        "--lease",
        action="store_true",
        help=f"Hold exclusive flock at --lease-path (default {DEFAULT_LOCK_PATH})",
    )
    parser.add_argument("--lease-path", type=Path, default=DEFAULT_LOCK_PATH)
    parser.add_argument(
        "--no-lease",
        action="store_true",
        help="Do not take a reach lease (Pi local by-id with single service)",
    )
    parser.add_argument(
        "--logs-root",
        type=Path,
        default=REPO_ROOT / "logs",
    )
    args = parser.parse_args(argv)

    take_lease = args.lease or (
        not args.no_lease and not args.fixture and args.port is not None
    )
    # Default: lease when connecting to a live port from this session helper.
    if args.no_lease:
        take_lease = False

    lease = None
    if take_lease:
        lease = acquire_reach_lease(args.lease_path, blocking=True)
        atexit.register(lease.release)
        print(f"reach_lease={lease.lock_path}", file=sys.stderr)

    try:
        import uvicorn
    except ImportError:
        print("uvicorn/fastapi required: run `uv sync --all-groups`", file=sys.stderr)
        return 2

    from ls55.service import LS55Service
    from ls55.web.app import create_app

    service = LS55Service(log_dir=REPO_ROOT / "logs" / "dashboard")
    query = ""

    if args.fixture:
        fixture_dir = REPO_ROOT / "tests" / "fixtures" / args.fixture
        if not (fixture_dir / "script.json").is_file():
            print(f"fixture not found: {fixture_dir}", file=sys.stderr)
            return 2
        if not args.gate_a_pass:
            print("Refusing: pass --gate-a-pass with --fixture", file=sys.stderr)
            return 2
        result = service.connect(
            fixture_dir=fixture_dir,
            gate_a_pass=True,
            compartment_closed=bool(args.compartment_closed),
            clear_busy=bool(args.clear_busy),
            busy_wait_s=float(args.busy_wait),
            link_retries=int(args.link_retries),
        )
        print(
            f"preconnected fixture={args.fixture} ok={result.get('ok')}",
            file=sys.stderr,
        )
        query = f"?fixture={args.fixture}"
    elif args.port:
        if not args.gate_a_pass:
            print("Refusing: pass --gate-a-pass with --port", file=sys.stderr)
            return 2
        result = service.connect(
            port=args.port,
            gate_a_pass=True,
            compartment_closed=bool(args.compartment_closed),
            clear_busy=bool(args.clear_busy),
            busy_wait_s=float(args.busy_wait),
            link_retries=int(args.link_retries),
        )
        print(
            f"preconnected port={args.port} ok={result.get('ok')} "
            f"state={service.snapshot().state}",
            file=sys.stderr,
        )

    app = create_app(service=service, logs_root=args.logs_root)
    print(
        f"LS 55 IOP → http://{args.host}:{args.http_port}/{query}",
        file=sys.stderr,
    )
    uvicorn.run(
        app,
        host=args.host,
        port=args.http_port,
        log_level="info",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
