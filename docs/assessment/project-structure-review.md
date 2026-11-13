# Project Structure Review

November 9, 2026 | Code, documentation, roadmap, and data-collection layout

> **Purpose:** Freeze a logical structure for continued software development and DIY data collection after hardware bring-up and the first usefulness-gate series. Durable published series live under [`data/`](../../data/); scratch/bring-up stays in gitignored `logs/`.

---

## 1. Verdict

| Area | Status | Notes |
| --- | --- | --- |
| **Docs taxonomy** | Sound | `reference` / `issues` / `software` / `experiments` / `assessment` / `talks` / `vendor` — see [`../README.md`](../README.md) |
| **Software stages** | Stage 0 **PASS**; Stage 1 **OPEN** | Console + §7 sidecar exist in-tree; await [Stage 1 sign-off](../software/stage1-operator-signoff.md) |
| **Code layering** | Solid core | protocol → transport → transactions → workflows → `LS55Service` → web |
| **Data provenance** | Dual schemas → unifying | Experiment CLIs historically wrote flat JSON; dashboard used §7. Published catalog + CLI writers now target §7 with relative paths |
| **Hardware blockers** | Gate D open; fold mirrors on order | Full Expts 1–5 and factory SNR claims deferred; [transmission fold-mirror](transmission-fold-mirror.md) is Stage 4+ |

---

## 2. Target data flow

```text
docs/experiments/*.md          (SOP / CLI / method lock)
        │
        ▼
logs/<experiment>/             (local working copy — gitignored)
        │
        ├─ summarize_* / notebook
        │
        ▼
data/published/<exp>/<series>/ (tracked CSV + §7 JSON + summary)
        │
        ▼
docs/assessment/*-baseline.md  (go/no-go verdict + figures/)
```

Machine index: [`data/catalog.json`](../../data/catalog.json). Policy: [`data/README.md`](../../data/README.md).

---

## 3. Code structure (current)

| Layer | Modules |
| --- | --- |
| Protocol / I/O | `protocol`, `scan`, `transport`, `transactions`, `hexdump` |
| Stage 0 safety | `discover`, `source`, `kill_xe` CLI |
| Bring-up harnesses | `stage1`, `stage2`, `es_cycle`, `freepath`, `identity` |
| Stage 1 acquire/review | `control`, `acquire`, `sidecar`, `review`, `plot_spectrum` |
| Operator console | `service` (~1.3k LOC actor), `web/` |
| Experiment CLIs | `scripts/run_{water_raman,tonic_water,vitamin_b,freepath}_serial.py` |

**Known debt (deferred):** split `LS55Service`; retire parallel freepath vs acquire scan stacks; console entry points; notebook output bloat.

---

## 4. Documentation / roadmap sync

- Root README **Next** = Stage 1 operator sign-off (Stage 0 already PASS).
- Fold-mirror design: [transmission-fold-mirror.md](transmission-fold-mirror.md), linked from roadmap Stage 4+ and known-issues §7.
- Experiment procedures vs assessments remain separated (procedure ≠ verdict).

---

## 5. Prioritized backlog

1. **Stage 1 live sign-off** — [stage1-operator-signoff.md](../software/stage1-operator-signoff.md).
2. **Gate D** — secure square-bore seat; redo water Raman vs DIY baseline.
3. **Finish §7 everywhere** — new runs already §7; migrate remaining local `logs/` only as needed when republishing.
4. **Fold-mirror install + align** when mirrors arrive.
5. **Service modularization** when Stage 2 features start landing.
6. **Notebook hygiene** — done for DIY baselines: per-series notebooks under [`notebooks/`](../../notebooks/) with cleared outputs; shared loaders in [`notebooks/_lib/`](../../notebooks/_lib/).

---

## Sources

1. [features-and-roadmap.md](../software/features-and-roadmap.md)
2. [known-issues-and-limitations.md](../issues/known-issues-and-limitations.md)
3. Baselines: [water-raman](water-raman-baseline.md), [tonic-water](tonic-water-baseline.md), [vitamin-b](vitamin-b-baseline.md)
4. [data/catalog.json](../../data/catalog.json)
