import json
import re
from pathlib import Path

DEV_REGEX = re.compile(r"[\u0900-\u097F]+")

RAG_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = RAG_ROOT.parent
DATA_BASE = RAG_ROOT / "data" / "vedas"
REPORT_DIR = Path(__file__).resolve().parent


def validate_sanskrit(path: Path):
    warnings = []
    rel = path.relative_to(REPO_ROOT)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    for i, rec in enumerate(data):
        sk = rec.get("sanskrit", "")
        if not DEV_REGEX.search(sk):
            warnings.append(f"{rel} record {i}: Sanskrit missing or not in Devanagari")

    return warnings


def main():
    report = {}
    for file_path in sorted(DATA_BASE.rglob("*.json")):
        rel = str(file_path.relative_to(REPO_ROOT))
        report[rel] = validate_sanskrit(file_path)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORT_DIR / "sanskrit_report.json"
    with open(out_path, "w", encoding="utf-8") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)

    print(f"✔ Sanskrit validation complete -> {out_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
