"""Run with python -m src.run_pipeline from the repository root."""

import argparse
import csv
import json
import sys
from pathlib import Path

from .analyze import analyze
from .build_excel import build_excel
from .build_pptx import build_pptx
from .ingest_validate import ValidationError, load_inputs

EXCEL_NAME = "hk_medical_claims_cx_report.xlsx"
PPTX_NAME = "hk_medical_claims_cx_deck.pptx"


def run(data_dir: Path, reports_dir: Path, processed_dir: Path):
    cases, stats, sources = load_inputs(data_dir)
    metrics = analyze(cases, stats)
    reports_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    build_excel(reports_dir / EXCEL_NAME, cases, stats, metrics)
    build_pptx(reports_dir / PPTX_NAME, metrics, cases, sources)
    with (processed_dir / "coded_cases.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(cases[0]))
        writer.writeheader()
        writer.writerows(cases)
    (processed_dir / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=Path("data"), type=Path)
    parser.add_argument("--reports-dir", default=Path("reports"), type=Path)
    parser.add_argument("--processed-dir", type=Path)
    args = parser.parse_args()
    try:
        metrics = run(args.data_dir, args.reports_dir, args.processed_dir or args.data_dir / "processed")
    except (ValidationError, OSError) as exc:
        print(f"Report generation failed: {exc}", file=sys.stderr)
        return 1
    print(f"Validated {metrics['case_count']} cases. Wrote Excel and PowerPoint to {args.reports_dir}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
