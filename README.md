# spectrometer-lab

Python RS-232 control and acquisition toolkit for a PerkinElmer LS 55 fluorescence spectrometer (this bench unit, firmware **F1**).

## Status

- **Completed:** Hardware bring-up and RS-232 verification (Stages 1–3 **PASS** on 2026-10-28). **Stage 0** robust bootup / connection **PASS** (2026-11-03). DIY baselines published under [`data/published/`](data/published/): water Raman (~395 nm, SNR ~123 — not factory `500:1`), tonic-water usefulness gate (~447 nm at ~`1:450`), vitamin B tablet survey (B6/folate go; visible B12 null after sanity).
- **Sample holder:** Gate D (seating and holding) closed 2026-12-29 with the [Biokinetics cell holder](docs/reference/biokinetics-cell-holder.md).
- **Open:** Stage 1 operator console implemented in-tree but **awaiting sign-off**. Fold-mirror transmission fixture on order — [Transmission Fold Mirror](docs/assessment/transmission-fold-mirror.md). See [Known Issues](docs/issues/known-issues-and-limitations.md) and [Project Structure Review](docs/assessment/project-structure-review.md).
- **Next stage:** **Stage 1** operator console sign-off ([checklist](docs/software/stage1-operator-signoff.md); [roadmap](docs/software/features-and-roadmap.md)). Launch locally with `uv run python scripts/run_dashboard.py` → http://127.0.0.1:8055/ .

## Installation

Uses [uv](https://docs.astral.sh/uv/) for the virtualenv and lockfile (`uv.lock`).

```bash
# Install uv if needed: https://docs.astral.sh/uv/getting-started/installation/
uv sync --all-groups
uv run pytest -q
```

Run tools with `uv run …` (or `source .venv/bin/activate` after sync). Per-series analysis notebooks (see [`notebooks/README.md`](notebooks/README.md)):

```bash
uv run jupyter notebook notebooks/01_water-raman_20261103-1629.ipynb
# or rebuild outputs (do not commit large outputs):
uv run jupyter nbconvert --to notebook --execute \
  notebooks/01_water-raman_20261103-1629.ipynb --inplace
```

## Quick Connect

| Parameter | Setting |
| --- | --- |
| Serial framing | **9600 baud, 8N1** (fixed in firmware) |
| Command terminator | Single **CR** (`\r`) |
| Output pacing | Prompted by default (`0x11` DC1 per record); host XON/XOFF and RTS/CTS disabled |
| Preferred adapter | Prolific USB–RS232 + short DE9–DB25 cable (`9:3↔25:3, 9:2↔25:2, 9:5↔25:7`) |
| Linux device path | `/dev/serial/by-id/...` (close competing serial programs before running scripts) |
| Resting state | **Xe / excitation shutter OFF** (`$ES 1`) — firmware powers on with source ON; host forces OFF when idle to save lamp life and cut noise |

Full protocol specification: [docs/reference/serial-protocol.md](docs/reference/serial-protocol.md).

### Common Commands

```bash
# Kill Xe / excitation shutter now ($ES 1 + verify; auto-finds the adapter)
uv run python scripts/kill_xe.py
# or: --port /dev/serial/by-id/<your-adapter>

# Discover / safe-idle: wait through boot, refuse if busy, force Xe OFF
uv run python scripts/discover_device.py --gate-a-pass
# or: --port /dev/serial/by-id/<your-adapter> --gate-a-pass

# Read-only instrument identity and configuration dump
uv run python scripts/dump_instrument_identity.py \
  --port /dev/serial/by-id/<your-adapter> \
  --gate-a-pass --compartment-closed

# Empty-compartment emission scan (dark + source ON)
uv run python scripts/run_freepath_serial.py \
  --port /dev/serial/by-id/<your-adapter> \
  --stage2-pass --compartment-closed --baud 9600

# Offline serial-glitch corpus analyzer
uv run python scripts/analyze_serial_glitches.py

# Operator web console (status, staging, live scan, review)
uv run python scripts/run_dashboard.py
# Offline DUT demo (fixture power-on → safe idle):
uv run python scripts/run_dashboard.py --fixture demo_session --gate-a-pass --compartment-closed
# open http://127.0.0.1:8055/?fixture=demo_session

# Long-lived IOP session (serialize all cmds; optional reach lease)
# Prefer on cede-pi with local Prolific — see docs/software/pi-iop.md
uv run python scripts/run_iop_session.py --port /dev/serial/by-id/<adapter> \
  --gate-a-pass --compartment-closed --no-lease
```

Control plane (thin gateway / busy `0110` / demote byte bridge): [docs/software/control-plane.md](docs/software/control-plane.md).

## Repository Layout

| Path | Description |
| --- | --- |
| [`ls55/`](ls55/) | Core library: serial transport, prompted transactions, record parsers, scan helpers, operator service |
| [`scripts/`](scripts/) | CLI tools for identity dumps, Stage 1–3 verification, experiments, publish, and log analysis |
| [`tests/`](tests/) | Offline unit tests and recorded protocol fixtures |
| [`notebooks/`](notebooks/) | Per-series exploration notebooks + shared [`notebooks/_lib/`](notebooks/_lib/) |
| [`data/`](data/) | Curated published series (CSV + §7 sidecars) and [`catalog.json`](data/catalog.json) |
| `logs/` | Local bench scratch, bring-up, and dashboard probe logs (gitignored) |
| [`docs/`](docs/) | Project documentation index — see [`docs/README.md`](docs/README.md) |
| [`pyproject.toml`](pyproject.toml) / [`uv.lock`](uv.lock) | Project metadata and locked dependencies (uv) |

## Documentation

Full index: [docs/README.md](docs/README.md).

| Category | Document | Description |
| --- | --- | --- |
| **Reference** | [docs/reference/serial-protocol.md](docs/reference/serial-protocol.md) | RS-232 framing, prompted DC1 flow, command set, and status codes |
| **Reference** | [docs/reference/instrument-specs.md](docs/reference/instrument-specs.md) | Published specifications correlated with RS-232 commands and this bench DUT’s readbacks |
| **Reference** | [docs/reference/spectral-reference-charts.md](docs/reference/spectral-reference-charts.md) | How to read the wavelength and wavenumber charts: operating windows, UV / visible / near-IR, and normalized DIY intensities |
| **Issues** | [docs/issues/known-issues-and-limitations.md](docs/issues/known-issues-and-limitations.md) | Hardware, firmware, and software limitations plus open TODOs for feature work |
| **Issues** | [docs/issues/serial-link-glitch-taxonomy.md](docs/issues/serial-link-glitch-taxonomy.md) | Root-cause analysis of Class A (`0x01`) and Class B (`0xb5`) serial anomalies |
| **Software** | [docs/software/features-and-roadmap.md](docs/software/features-and-roadmap.md) | Post–bring-up software architecture, spectral corrections, and build order |
| **Software** | [docs/software/stage0-operator-signoff.md](docs/software/stage0-operator-signoff.md) | Stage 0 — robust bootup/connection (**PASS**); prerequisite for Stage 1 |
| **Software** | [docs/software/stage1-operator-signoff.md](docs/software/stage1-operator-signoff.md) | Stage 1 feature checklist — incomplete until operator sign-off |
| **Experiments** | [docs/experiments/fluorescence-home-lab.md](docs/experiments/fluorescence-home-lab.md) | Five baseline fluorescence experiments (uses the Biokinetics cell holder) |
| **Experiments** | [docs/experiments/water-raman.md](docs/experiments/water-raman.md) | Distilled-water Raman wavelength/SNR baseline in a quartz cuvette (Ex 350 nm, 10 nm slits) |
| **Experiments** | [docs/experiments/tonic-water.md](docs/experiments/tonic-water.md) | Tonic-water quinine emission usefulness gate (Ex 350 nm, 5 nm slits, Em 400–550 nm) |
| **Experiments** | [docs/experiments/vitamin-b.md](docs/experiments/vitamin-b.md) | B6 / folate / B12 tablet three-window emission survey (Ex 290 / 360 / 530 nm) |
| **Assessment** | [docs/assessment/project-structure-review.md](docs/assessment/project-structure-review.md) | Code/docs/roadmap/data layout review and backlog |
| **Assessment** | [docs/assessment/water-raman-baseline.md](docs/assessment/water-raman-baseline.md) | Distilled-water Raman DIY-fixture baseline: go/no-go, peak/SNR, continuum-residual figures |
| **Assessment** | [docs/assessment/tonic-water-baseline.md](docs/assessment/tonic-water-baseline.md) | Tonic-water DIY-fixture usefulness gate: go/no-go near 450 nm, ~1:450 unclipped series |
| **Assessment** | [docs/assessment/vitamin-b-baseline.md](docs/assessment/vitamin-b-baseline.md) | Vitamin B tablet DIY-fixture survey: B6/folate go, visible B12 null after sanity |
| **Assessment** | [docs/assessment/transmission-fold-mirror.md](docs/assessment/transmission-fold-mirror.md) | In-compartment fold-mirror \(T(\lambda)/A(\lambda)\) design + alignment (mirrors on order) |
| **Assessment** | [docs/assessment/measured-vs-specs.md](docs/assessment/measured-vs-specs.md) | DIY measured vs published specs: wavelength, SNR, clip, shutter, timing |
| **Assessment** | [docs/assessment/bringup-report.md](docs/assessment/bringup-report.md) | Completed bring-up report: wiring, adapter comparison, and Stage 1–3 bench records |
| **Assessment** | [docs/assessment/nvm-status-and-impact.md](docs/assessment/nvm-status-and-impact.md) | NVM contents, `$ME` health on this DUT, and impact on intensity/wavelength/slit operation |
| **Assessment** | [docs/assessment/ls55-uv-fiber-assessment.md](docs/assessment/ls55-uv-fiber-assessment.md) | Low-cost DIY UV fiber probe assessment: bare-fiber candidates, coupling to the compartment block, and tip renewal |
| **Data** | [data/README.md](data/README.md) / [data/catalog.json](data/catalog.json) | Published series policy and machine-readable catalog |
| **Vendor** | [docs/vendor/README.md](docs/vendor/README.md) | How to obtain the PerkinElmer LS 55 User's Guide (part 09934436) and place it locally |
