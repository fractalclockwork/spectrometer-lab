# Documentation index

| Category | Path | Role |
| --- | --- | --- |
| **Reference** | [reference/](reference/) | Stable RS-232 protocol, instrument specs, [Biokinetics cell holder](reference/biokinetics-cell-holder.md) (`L225-0145`), and the [wavelength / wavenumber chart guide](reference/spectral-reference-charts.md) |
| **Issues** | [issues/](issues/) | Known limitations, serial-glitch taxonomy, open TODOs |
| **Software** | [software/](software/) | Features/roadmap, Stage 0/1 sign-off, [control plane](software/control-plane.md), [Pi IOP](software/pi-iop.md); [IOP × lab-fabric roadmap](https://github.com/fractalclockwork/lab-fabric/blob/main/docs/iop-use-cases-roadmap.md) |
| **Experiments** | [experiments/](experiments/) | Procedures / SOPs / CLI recipes |
| **Assessment** | [assessment/](assessment/) | Bench results, DIY baselines, fixture design notes |
| **Talks** | [talks/](talks/) | Presentation materials |
| **Vendor** | [vendor/](vendor/) | How to obtain manuals locally (PDFs gitignored) |

Published measurement series (CSV + §7 sidecars): [`../data/`](../data/).

## Start here

1. Status + install: [../README.md](../README.md)
2. Roadmap: [software/features-and-roadmap.md](software/features-and-roadmap.md)
3. Structure review: [assessment/project-structure-review.md](assessment/project-structure-review.md)
4. Known issues: [issues/known-issues-and-limitations.md](issues/known-issues-and-limitations.md)

## Talks

| Document | Topic |
| --- | --- |
| [talks/sfsu-spectroscopy-intro.md](talks/sfsu-spectroscopy-intro.md) | Five-minute intro (serial → aqueous baselines) |
| [talks/sfsu-ls55-progress-roadmap.md](talks/sfsu-ls55-progress-roadmap.md) | Five-minute progress + roadmap ([HTML](talks/sfsu-ls55-progress-roadmap.html) · [PDF](talks/sfsu-ls55-progress-roadmap.pdf)) |

## Experiment SOPs (selected)

| Document | Topic |
| --- | --- |
| [experiments/water-raman.md](experiments/water-raman.md) | Distilled-water Raman wavelength / SNR |
| [experiments/eem.md](experiments/eem.md) | EEM theory + water-Raman ridge plan (A/B) |
| [experiments/holder-stray-light.md](experiments/holder-stray-light.md) | Holder stray light (bare Al vs black, ports, liner/insert) + material fluorescence screen |
| [experiments/fluorescence-home-lab.md](experiments/fluorescence-home-lab.md) | Five aqueous fluorescence experiments |

## Assessment highlights

| Document | Topic |
| --- | --- |
| [assessment/bringup-report.md](assessment/bringup-report.md) | Hardware bring-up Stages 1–3 |
| [assessment/water-raman-baseline.md](assessment/water-raman-baseline.md) | DIY water Raman go/no-go |
| [assessment/eem-cuvB-2p5nm-20261204.md](assessment/eem-cuvB-2p5nm-20261204.md) | Water Raman EEM @ 2.5 nm + future experiment roadmap |
| [assessment/tonic-water-baseline.md](assessment/tonic-water-baseline.md) | Tonic-water usefulness gate |
| [assessment/vitamin-b-baseline.md](assessment/vitamin-b-baseline.md) | B6 / folate / visible survey |
| [assessment/transmission-fold-mirror.md](assessment/transmission-fold-mirror.md) | Stage 4+ fold-mirror \(T/A\) fixture |
| [assessment/ls55-uv-fiber-assessment.md](assessment/ls55-uv-fiber-assessment.md) | DIY UV fiber probe |
| [assessment/project-structure-review.md](assessment/project-structure-review.md) | Repo / data layout review |
