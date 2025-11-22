import json
import math
import os
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List

RAG_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = RAG_ROOT.parent
DATA_BASE = RAG_ROOT / "data" / "vedas"
REPORT_DIR = Path(__file__).resolve().parent

_reference_override = os.getenv("ACCURACY_REFERENCE_PATH")
REFERENCE_PATH = Path(_reference_override) if _reference_override else REPORT_DIR / "reference_translations.json"
THRESHOLD = float(os.getenv("ACCURACY_THRESHOLD", "0.75"))

TOKEN_REGEX = re.compile(r"[\w\u0900-\u097F]+", re.UNICODE)


def tokenize(text: str) -> List[str]:
    return TOKEN_REGEX.findall(text.lower())


def embed(text: str) -> Dict[str, float]:
    counts = Counter(tokenize(text))
    if not counts:
        return {}
    norm = math.sqrt(sum(v * v for v in counts.values())) or 1.0
    return {token: value / norm for token, value in counts.items()}


def cosine_similarity(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
    if not vec_a or not vec_b:
        return 0.0
    shared = set(vec_a.keys()) & set(vec_b.keys())
    score = sum(vec_a[token] * vec_b[token] for token in shared)
    return max(0.0, min(1.0, score))


def load_references() -> Dict[str, Dict[str, str]]:
    if not REFERENCE_PATH.exists():
        return {}

    with open(REFERENCE_PATH, encoding="utf-8") as ref_file:
        payload = json.load(ref_file)

    if isinstance(payload, dict):
        return payload

    return {entry["id"]: entry for entry in payload if isinstance(entry, dict) and entry.get("id")}


def evaluate_file(path: Path, references: Dict[str, Dict[str, str]]):
    rel = str(path.relative_to(REPO_ROOT))
    with open(path, encoding="utf-8") as source:
        data = json.load(source)

    matched = []
    missing_ids = []
    low_conf = []

    for rec in data:
        rec_id = rec.get("id")
        if not rec_id:
            continue

        ref = references.get(rec_id)
        if not ref:
            missing_ids.append(rec_id)
            continue

        generated_text = rec.get("translation", "")
        reference_text = ref.get("translation") or ref.get("text", "")
        score = cosine_similarity(embed(generated_text), embed(reference_text))
        item = {"id": rec_id, "score": round(score, 4)}
        matched.append(item)
        if score < THRESHOLD:
            low_conf.append(item)

    avg_score = round(
        sum(entry["score"] for entry in matched) / len(matched),
        4,
    ) if matched else 0.0

    return {
        "file": rel,
        "total_records": len(data),
        "reference_matches": len(matched),
        "average_similarity": avg_score,
        "low_confidence": low_conf,
        "missing_reference_ids": missing_ids,
    }


def main():
    references = load_references()
    files = sorted(DATA_BASE.rglob("*.json"))
    evaluations = [evaluate_file(path, references) for path in files]

    reference_entry = None
    if REFERENCE_PATH.exists():
        try:
            reference_entry = str(REFERENCE_PATH.relative_to(REPO_ROOT))
        except ValueError:
            reference_entry = str(REFERENCE_PATH)

    report = {
        "reference_path": reference_entry,
        "threshold": THRESHOLD,
        "files": evaluations,
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORT_DIR / "accuracy_report.json"
    with open(out_path, "w", encoding="utf-8") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)

    print(f"✔ Accuracy validation complete -> {out_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
