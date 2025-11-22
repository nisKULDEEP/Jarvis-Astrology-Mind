import json
from pathlib import Path

REQUIRED_FIELDS = [
    "id",
    "category",
    "work",
    "chapter",
    "verse_start",
    "verse_end",
    "sanskrit",
    "iast",
    "translation",
    "commentary",
    "effects",
    "tags",
    "source_note",
]

RAG_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = RAG_ROOT.parent
DATA_BASE = RAG_ROOT / "data" / "vedas"
REPORT_DIR = Path(__file__).resolve().parent


def validate_file(path: Path):
    rel = path.relative_to(REPO_ROOT)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    errors = []
    for i, rec in enumerate(data):
        for field in REQUIRED_FIELDS:
            if field not in rec:
                errors.append(f"{rel} record {i}: Missing {field}")

    return errors


def main():
    json_files = sorted(DATA_BASE.rglob("*.json"))
    report = {}
    for file_path in json_files:
        rel = str(file_path.relative_to(REPO_ROOT))
        report[rel] = validate_file(file_path)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORT_DIR / "schema_report.json"
    with open(out_path, "w", encoding="utf-8") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)

    print(f"✔ Schema validation complete -> {out_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
