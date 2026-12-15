"""Run the whole project pipeline end to end, in order.

generate -> clean -> load/query -> analysis/KPIs -> charts -> data layer
-> Power BI export -> Excel dashboard -> PDF reports -> reconciliation
-> tests. Optional steps are skipped if their script is not present.
Exits non-zero on the first failing step.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEPS = [
    "src/01_generate_data.py",
    "src/02_clean_data.py",
    "src/03_load_and_query.py",
    "src/04_analysis.py",
    "src/generate_charts.py",
    "src/prepare_data_layer.py",
    "src/export_powerbi_assets.py",
    "src/create_excel_dashboard.py",
    "src/generate_reports.py",
    "src/reconciliation.py",
    "tests/test_pipeline.py",
]


def main():
    for step in STEPS:
        path = ROOT / step
        if not path.exists():
            print(f"skip (not present): {step}")
            continue
        print(f"\n=== {step} ===")
        result = subprocess.run([sys.executable, str(path)], cwd=ROOT)
        if result.returncode != 0:
            raise SystemExit(f"Pipeline failed at {step}")
    print("\nPipeline complete: all steps succeeded.")


if __name__ == "__main__":
    main()
