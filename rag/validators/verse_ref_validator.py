import json
from pathlib import Path

RAG_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = RAG_ROOT.parent
DATA_BASE = RAG_ROOT / "data" / "vedas"
REPORT_DIR = Path(__file__).resolve().parent


def looks_like_int(value):
    try:
        int(value)
        return True
    except Exception:
        return False


def validate_refs(path: Path):
    errors = []
    rel = path.relative_to(REPO_ROOT)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    for i, rec in enumerate(data):
        chap = rec.get("chapter")
        v_start = rec.get("verse_start")
        v_end = rec.get("verse_end")

        if chap is None or not looks_like_int(chap) or int(chap) <= 0:
            errors.append(f"{rel} record {i}: Invalid chapter {chap}")
        if v_start is None or not looks_like_int(v_start) or int(v_start) <= 0:
            errors.append(f"{rel} record {i}: Invalid verse_start {v_start}")
        if v_end is None or not looks_like_int(v_end) or int(v_end) < int(v_start or 0):
            errors.append(
                f"{rel} record {i}: Invalid verse_end {v_end} (must be >= verse_start)"
            )

    return errors


def main():
    report = {}
    for file_path in sorted(DATA_BASE.rglob("*.json")):
        rel = str(file_path.relative_to(REPO_ROOT))
        report[rel] = validate_refs(file_path)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORT_DIR / "verse_ref_report.json"
    with open(out_path, "w", encoding="utf-8") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)

    print(f"✔ Verse reference validation complete -> {out_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
