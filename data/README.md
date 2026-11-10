# Published measurement catalog

Curated go/no-go and baseline series for this bench LS 55. Raw bench scratch, bring-up harnesses, and dashboard probe logs stay under gitignored `logs/`.

## Layout

```
data/
  catalog.json                 # machine-readable series index
  published/
    <experiment>/<series_id>/
      <run>.csv                # spectrum (corrected or freepath)
      <run>.json               # roadmap §7 sidecar (relative paths)
      <series_id>-summary.json # summarize_* aggregate
      blanks/                  # matched freepath / solvent blanks
```

**Tracked:** CSV + §7 JSON + series summary.  
**Not tracked here:** raw RS-232 `.log` hex dumps, large PNGs (see `docs/assessment/figures/`).

## Publish a series

After collecting replicates under `logs/<experiment>/`:

```bash
uv run python scripts/publish_series.py --experiment water-raman
# or all built-in DIY baselines:
uv run python scripts/publish_series.py --experiment all
```

## Geometry tags

Sidecar `optical_path_config.geometry`:

| Tag | Meaning |
| --- | --- |
| `right_angle_4w` | Standard fluorescence (published DIY series) |
| `free_path` | Empty-compartment / freepath blank |
| `transmission_2w_mirror` | Fold-mirror transmittance (Stage 4+) |
| `uv_fiber_probe` | Fiber probe (assessment only for now) |
