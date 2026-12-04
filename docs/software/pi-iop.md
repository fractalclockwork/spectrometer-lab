# Run LS 55 IOP on cede-pi (local Prolific)

December 4, 2026 | Production reach recipe — thin gateway, instrument service on the Pi

See [control-plane.md](control-plane.md) for ownership (gateway = attach; IOP = serialize + busy).

## Prerequisites

- SSH: `ssh pi@cede-pi.local`
- Prolific adapter on the Pi:
  ```bash
  ls -la /dev/serial/by-id/usb-Prolific*
  ```
- This repo checked out on the Pi (e.g. `~/src/spectrometer-lab`) with `uv sync --all-groups`
- User in `dialout` (CEDE bootstrap usually provides this)

## Start IOP (on the Pi)

Bind on all interfaces so the Dev-Host can reach the console. Prefer `--no-lease` when this is the only process using the Prolific node:

```bash
cd ~/src/spectrometer-lab
PORT=/dev/serial/by-id/usb-Prolific_Technology_Inc._USB-Serial_Controller-if00-port0

uv run python scripts/run_iop_session.py \
  --host 0.0.0.0 --http-port 8055 \
  --port "$PORT" \
  --gate-a-pass --compartment-closed \
  --link-retries 2 --busy-wait 30 \
  --no-lease
```

Or start without auto-connect and use the UI:

```bash
uv run python scripts/run_dashboard.py --host 0.0.0.0 --http-port 8055
# open http://cede-pi.local:8055/ → Connect with the by-id path
```

## Smoke from Dev-Host

```bash
# Safe idle
curl -s -X POST http://cede-pi.local:8055/api/shutter/off -H 'Content-Type: application/json' -d '{}'

# Or open the console and run Xe OFF / a short freepath scan from the UI
xdg-open http://cede-pi.local:8055/
```

HTTP client pattern (SDL): `LS55HttpClient("http://cede-pi.local:8055")` — connect / setup / scan / shutter off.

## What not to do for production

Do **not** rely on `gateway_serial_bridge.py` → `/tmp/ls55-bridge` for production campaigns. That path is **debug / break-glass** only (raw byte pipe, no busy awareness). If you must use it temporarily on the Dev-Host:

```bash
# Pi: serve (debug)
# Host: ssh -L + pty → /tmp/ls55-bridge
uv run python scripts/with_reach_lease.py -- \
  uv run python scripts/run_iop_session.py \
    --port /tmp/ls55-bridge --gate-a-pass --compartment-closed --lease
```

## Firewall / bind notes

`0.0.0.0:8055` is lab-LAN only by intent. Do not expose past the lab router without auth. For a tighter bind, use the Pi’s lab IP and Dev-Host VPN/LAN routes instead of `*.local` if mDNS is flaky.
