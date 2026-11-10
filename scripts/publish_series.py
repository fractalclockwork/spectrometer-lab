#!/usr/bin/env python3
"""Copy a go/no-go series from logs/ into data/published/ as §7 sidecars + CSV."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ls55.sidecar import finalize_experiment_sidecar, repo_relpath

SERIES_META: dict[str, dict[str, Any]] = {
    "water-raman": {
        "series_id": "20261103-1629",
        "assessment": "docs/assessment/water-raman-baseline.md",
        "figures": "docs/assessment/figures/water-raman-20261103",
        "geometry": "right_angle_4w",
        "status": "diy_baseline",
        "glob": "water-raman-*.json",
    },
    "tonic-water": {
        "series_id": "20261103-194005",
        "assessment": "docs/assessment/tonic-water-baseline.md",
        "figures": "docs/assessment/figures/tonic-water-20261103-194005",
        "geometry": "right_angle_4w",
        "status": "diy_baseline",
        "glob": "tonic-water-*.json",
    },
    "vitamin-b": {
        "series_id": "20261106-115225",
        "assessment": "docs/assessment/vitamin-b-baseline.md",
        "figures": "docs/assessment/figures/vitamin-b-20261106-115225",
        "geometry": "right_angle_4w",
        "status": "diy_baseline",
        "glob": "vitamin-b-*.json",
    },
}


def _resolve_blank(path_str: Optional[str], repo_root: Path) -> Optional[Path]:
    if not path_str:
        return None
    p = Path(path_str)
    if p.is_file():
        return p
    # Legacy absolute path on another host — try basename under logs/freepath.
    candidate = repo_root / "logs" / "freepath" / p.name
    if candidate.is_file():
        return candidate
    rel = repo_root / path_str
    if rel.is_file():
        return rel
    return None


def publish_one(
    experiment: str,
    *,
    series_id: str,
    log_dir: Path,
    out_root: Path,
    repo_root: Path,
    geometry: str,
    glob_pat: str,
) -> dict[str, Any]:
    dest = out_root / experiment / series_id
    blanks_dir = dest / "blanks"
    dest.mkdir(parents=True, exist_ok=True)
    blanks_dir.mkdir(parents=True, exist_ok=True)

    matched: list[Path] = []
    for path in sorted(log_dir.glob(glob_pat)):
        if path.name.endswith("-summary.json"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if data.get("series_id") != series_id:
            continue
        if data.get("experiment") not in (None, experiment):
            # vitamin-b / water-raman always set experiment; freepath blanks separate.
            if data.get("experiment") != experiment:
                continue
        matched.append(path)

    if not matched:
        raise SystemExit(
            f"No runs for {experiment} series_id={series_id} under {log_dir}"
        )

    blank_copied: dict[str, str] = {}
    published_runs: list[str] = []

    for src_json in matched:
        legacy = json.loads(src_json.read_text(encoding="utf-8"))
        stem = src_json.stem
        src_csv = src_json.with_suffix(".csv")
        if not src_csv.is_file():
            # try path recorded in sidecar
            recorded = legacy.get("csv")
            if recorded and Path(recorded).is_file():
                src_csv = Path(recorded)
            else:
                raise SystemExit(f"Missing CSV for {src_json}")

        dest_csv = dest / f"{stem}.csv"
        shutil.copy2(src_csv, dest_csv)

        blank_src = _resolve_blank(legacy.get("blank_csv"), repo_root)
        blank_rel = None
        if blank_src is not None:
            blank_name = blank_src.name
            dest_blank_csv = blanks_dir / blank_name
            if blank_name not in blank_copied:
                shutil.copy2(blank_src, dest_blank_csv)
                blank_json = blank_src.with_suffix(".json")
                if blank_json.is_file():
                    bdata = json.loads(blank_json.read_text(encoding="utf-8"))
                    if not bdata.get("experiment"):
                        bdata["experiment"] = "freepath"
                    bside = finalize_experiment_sidecar(
                        bdata,
                        repo_root=repo_root,
                        geometry="free_path",
                        method_name="freepath",
                        script_name="scripts/publish_series.py",
                        strip_spectra=True,
                    )
                    # Rewrite blank artifact paths relative to repo after copy.
                    bside["artifacts"] = {
                        "csv": repo_relpath(dest_blank_csv, repo_root),
                    }
                    bside["csv"] = bside["artifacts"]["csv"]
                    (blanks_dir / blank_json.name).write_text(
                        json.dumps(bside, indent=2) + "\n",
                        encoding="utf-8",
                    )
                blank_copied[blank_name] = repo_relpath(dest_blank_csv, repo_root) or ""
            blank_rel = blank_copied[blank_name]

        # Point legacy fields at published locations before upgrade.
        legacy = dict(legacy)
        legacy["csv"] = str(dest_csv)
        legacy["png"] = None  # PNGs stay in docs/assessment/figures
        if blank_rel:
            legacy["blank_csv"] = str(repo_root / blank_rel)
        # Drop host-absolute raw log from published record (not tracked).
        legacy.pop("raw_log", None)

        side = finalize_experiment_sidecar(
            legacy,
            repo_root=repo_root,
            geometry=geometry,
            method_name=experiment,
            script_name="scripts/publish_series.py",
            strip_spectra=True,
        )
        side["artifacts"] = {
            k: v
            for k, v in {
                "csv": repo_relpath(dest_csv, repo_root),
                "blank_csv": blank_rel,
            }.items()
            if v
        }
        side["csv"] = side["artifacts"].get("csv")
        side["blank_csv"] = blank_rel
        side["png"] = None
        if side.get("review_analysis") is not None and blank_rel:
            side["review_analysis"] = dict(side["review_analysis"])
            side["review_analysis"]["blank_csv"] = blank_rel

        dest_json = dest / f"{stem}.json"
        dest_json.write_text(json.dumps(side, indent=2) + "\n", encoding="utf-8")
        published_runs.append(stem)

    # Copy or rewrite series summary with relative log_dir.
    src_summary = log_dir / f"{series_id}-summary.json"
    dest_summary = dest / f"{series_id}-summary.json"
    if src_summary.is_file():
        summary = json.loads(src_summary.read_text(encoding="utf-8"))
        summary["log_dir"] = repo_relpath(dest, repo_root)
        summary["published_runs"] = published_runs
        dest_summary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    return {
        "experiment": experiment,
        "series_id": series_id,
        "path": repo_relpath(dest, repo_root),
        "summary_path": repo_relpath(dest_summary, repo_root)
        if dest_summary.is_file()
        else None,
        "n_runs": len(published_runs),
        "blanks": sorted(blank_copied.values()),
        "runs": published_runs,
    }


def update_catalog(
    catalog_path: Path,
    entry: dict[str, Any],
    *,
    assessment: str,
    figures: str,
    geometry: str,
    status: str,
) -> None:
    if catalog_path.is_file():
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    else:
        catalog = {"schema_version": "1.0", "series": []}
    series_list: list[dict[str, Any]] = list(catalog.get("series") or [])
    record = {
        "experiment": entry["experiment"],
        "series_id": entry["series_id"],
        "status": status,
        "geometry": geometry,
        "path": entry["path"],
        "summary_path": entry["summary_path"],
        "assessment": assessment,
        "figures": figures,
        "n_runs": entry["n_runs"],
    }
    series_list = [
        s
        for s in series_list
        if not (
            s.get("experiment") == record["experiment"]
            and s.get("series_id") == record["series_id"]
        )
    ]
    series_list.append(record)
    series_list.sort(key=lambda s: (s.get("experiment") or "", s.get("series_id") or ""))
    catalog["series"] = series_list
    catalog_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_path.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Publish a DIY go/no-go series from logs/<experiment>/ into "
            "data/published/<experiment>/<series_id>/ (CSV + §7 JSON)."
        )
    )
    parser.add_argument(
        "--experiment",
        choices=sorted(SERIES_META.keys()) + ["all"],
        default="all",
    )
    parser.add_argument(
        "--series-id",
        default=None,
        help="Override series id (default from built-in table)",
    )
    parser.add_argument(
        "--log-dir",
        type=Path,
        default=None,
        help="Override source log dir (default logs/<experiment>)",
    )
    parser.add_argument(
        "--out-root",
        type=Path,
        default=REPO_ROOT / "data" / "published",
    )
    parser.add_argument(
        "--catalog",
        type=Path,
        default=REPO_ROOT / "data" / "catalog.json",
        help="Catalog JSON to update (default: data/catalog.json)",
    )
    parser.add_argument(
        "--no-catalog",
        action="store_true",
        help="Do not update catalog.json",
    )
    args = parser.parse_args(argv)

    experiments = (
        sorted(SERIES_META.keys()) if args.experiment == "all" else [args.experiment]
    )
    catalog_path = args.catalog

    for experiment in experiments:
        meta = SERIES_META[experiment]
        series_id = args.series_id or meta["series_id"]
        log_dir = args.log_dir or (REPO_ROOT / "logs" / experiment)
        entry = publish_one(
            experiment,
            series_id=series_id,
            log_dir=log_dir,
            out_root=args.out_root,
            repo_root=REPO_ROOT,
            geometry=meta["geometry"],
            glob_pat=meta["glob"],
        )
        if not args.no_catalog:
            update_catalog(
                catalog_path,
                entry,
                assessment=meta["assessment"],
                figures=meta["figures"],
                geometry=meta["geometry"],
                status=meta["status"],
            )
        print(
            f"published {experiment}/{series_id} "
            f"n_runs={entry['n_runs']} → {entry['path']}",
            file=sys.stderr,
        )

    if not args.no_catalog:
        print(f"catalog={catalog_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
