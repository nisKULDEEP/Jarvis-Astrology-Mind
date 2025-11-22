import json
from pathlib import Path


RAG_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = RAG_ROOT.parent
REPORT_DIR = Path(__file__).resolve().parent
LOGS_DIR = RAG_ROOT / "logs"

REPORT_FILES = [
    REPORT_DIR / "schema_report.json",
    REPORT_DIR / "sanskrit_report.json",
    REPORT_DIR / "verse_ref_report.json",
    REPORT_DIR / "accuracy_report.json",
]

PIPELINE_SUMMARY = LOGS_DIR / "pipeline_run_summary.json"


def main():
    consolidated = {}
    for path in REPORT_FILES:
        key = path.name
        if path.exists():
            with open(path, encoding="utf-8") as f:
                consolidated[key] = json.load(f)
        else:
            consolidated[key] = {"error": "report not found"}

    if PIPELINE_SUMMARY.exists():
        with open(PIPELINE_SUMMARY, encoding="utf-8") as summary_file:
            consolidated[PIPELINE_SUMMARY.name] = json.load(summary_file)

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = LOGS_DIR / "full_validation_report.json"
    with open(out_path, "w", encoding="utf-8") as out:
        json.dump(consolidated, out, indent=2, ensure_ascii=False)

    print(f"✔ Consolidated validation report written to {out_path.relative_to(REPO_ROOT)}.")


if __name__ == "__main__":
    main()
