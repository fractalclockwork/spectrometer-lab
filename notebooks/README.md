# Analysis notebooks

One exploration notebook per published DIY series. Shared loaders live in [`_lib/`](_lib/).

| Notebook | Series | Assessment | Data |
| --- | --- | --- | --- |
| [01_water-raman_20261103-1629.ipynb](01_water-raman_20261103-1629.ipynb) | `water-raman` / `20261103-1629` | [water-raman-baseline.md](../docs/assessment/water-raman-baseline.md) | [`data/published/water-raman/20261103-1629/`](../data/published/water-raman/20261103-1629/) |
| [02_tonic-water_20261103-194005.ipynb](02_tonic-water_20261103-194005.ipynb) | `tonic-water` / `20261103-194005` | [tonic-water-baseline.md](../docs/assessment/tonic-water-baseline.md) | [`data/published/tonic-water/20261103-194005/`](../data/published/tonic-water/20261103-194005/) |
| [03_vitamin-b_20261106-115225.ipynb](03_vitamin-b_20261106-115225.ipynb) | `vitamin-b` / `20261106-115225` | [vitamin-b-baseline.md](../docs/assessment/vitamin-b-baseline.md) | [`data/published/vitamin-b/20261106-115225/`](../data/published/vitamin-b/20261106-115225/) |

Catalog index: [`data/catalog.json`](../data/catalog.json).

## Run

```bash
uv sync --all-groups
uv run jupyter notebook notebooks/01_water-raman_20261103-1629.ipynb
# or rebuild outputs without committing them:
uv run jupyter nbconvert --to notebook --execute \
  notebooks/01_water-raman_20261103-1629.ipynb --inplace
```

Committed notebooks keep **cleared outputs** (re-execute locally). Loaders prefer `data/published/`; they fall back to `logs/<experiment>/` only if the published series directory is missing.
