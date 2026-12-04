# Control plane — thin gateway, instrument-owned serialization

December 4, 2026 | Contract for LS 55 (and later instruments) on `cede-pi`

## Rule

The **gateway stays thin**. It provides USB attach and an exclusive path to a device node. It does **not** frame `$` commands, prompt with DC1, interpret busy, or own Xe policy.

The **instrument IOP** (`LS55Service` in this repo) owns:

- One-at-a-time command serialization (single worker queue)
- Prompted RS-232 dialogue
- Busy monitoring (`0110`)
- Safe stop / `kill_xe` (`$ES 1`)

```mermaid
flowchart TB
  Client["Campaign CLI / orchestrator / HTTP client"]
  IOP["LS55Service single worker"]
  Reach["Exclusive serial reach local by-id or debug bridge"]
  Dev["LS 55"]

  Client -->|"HTTP :8055 or in-process"| IOP
  IOP -->|"one txn + busy 0110"| Reach
  Reach --> Dev
```

## Ownership split

| Layer | Owns | Does not own |
| --- | --- | --- |
| Gateway / CEDE / future lab-fabric thread | by-id path, SSH reach, “exclusive while leased” | `$` framing, DC1, busy, Xe |
| Instrument IOP ([`ls55/service.py`](../../ls55/service.py)) | Serialize commands; `0110` busy; kill_xe / abort | Lab inventory, multi-user scheduling |
| Orchestrator | Who may use the instrument | Serial bytes |

### Busy vs completion codes

| Code | Meaning | Host policy |
| --- | --- | --- |
| **`0110`** | Instrument **busy** (job running) | Leave shutter alone; wait, or Connect with `clear_busy` (`$AB`) then rediscover |
| **`0002`** | Unrecognized / invalid-state **completion** | Terminal for that transaction; idle `$AB` often returns `0002` — not “busy” |
| **`0000`** | OK | Continue |

## Preferred production reach

Run this repo’s HTTP IOP **on the Pi**, opening the Prolific by-id **locally**:

```bash
# On cede-pi (see pi-iop.md)
uv run python scripts/run_dashboard.py --host 0.0.0.0 --http-port 8055
# Dev-Host → http://cede-pi.local:8055/  (Connect with by-id port)
```

No TCP↔serial PTY for production. Gateway overhead = one instrument process, not a fabric/RPC stack.

## Near-term / debug reach

When the IOP still runs on the Dev-Host:

1. Hold an exclusive **reach lease** (`ls55.reach_lease` / `scripts/with_reach_lease.py`) so two sessions do not race `/tmp/ls55-bridge`.
2. Prefer one long-lived `LS55Service` (dashboard) over many `run_*_serial.py` processes each opening the PTY.
3. The SDL `gateway_serial_bridge.py` byte pipe is **debug / break-glass only** — no framing or busy logic there.

```bash
# Example: serialize CLI campaigns behind a lease
uv run python scripts/with_reach_lease.py -- \
  uv run python scripts/kill_xe.py --port /tmp/ls55-bridge
```

## Link faults

`timeout: timeout with empty read` is an IOP/link classification (empty RX after DC1 prompting), often seen on a flaky remote byte bridge. Retries and Xe restore belong in the **service**, not in the bridge.

## Related

- Pi deploy recipe: [pi-iop.md](pi-iop.md)
- IOP + lab-fabric roadmap (use cases → general automation): [lab-fabric iop-use-cases-roadmap](https://github.com/fractalclockwork/lab-fabric/blob/main/docs/iop-use-cases-roadmap.md) (sibling repo `~/src/lab-fabric/docs/iop-use-cases-roadmap.md`)
- Water Raman gateway notes: [../experiments/water-raman.md](../experiments/water-raman.md) §10
- Protocol reference: [../reference/serial-protocol.md](../reference/serial-protocol.md)
