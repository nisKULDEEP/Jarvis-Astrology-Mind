import json
import os
import subprocess
from pathlib import Path


SCRIPT_PATH = Path(__file__).resolve()
RAG_ROOT = SCRIPT_PATH.parents[1]
REPO_ROOT = RAG_ROOT.parent

DATASETS = [
    RAG_ROOT / "scripts" / "generate_bphs.py",
    RAG_ROOT / "scripts" / "generate_saravali.py",
    RAG_ROOT / "scripts" / "generate_phaladeepika.py",
    RAG_ROOT / "scripts" / "generate_kalaprakasika.py",
    RAG_ROOT / "scripts" / "generate_lp.py",
    RAG_ROOT / "scripts" / "generate_uttarakalamrita.py",
]

VALIDATORS = [
    RAG_ROOT / "validators" / "schema_validator.py",
    RAG_ROOT / "validators" / "sanskrit_validator.py",
    RAG_ROOT / "validators" / "verse_ref_validator.py",
    RAG_ROOT / "validators" / "accuracy_validator.py",
    RAG_ROOT / "validators" / "report_generator.py",
]

STOP_ON_ERROR = os.getenv("ASSEMBLE_STOP_ON_ERROR", "0") == "1"


def _run_scripts(label, scripts):
    results = []
    print(f"\n{label}\n")

    for script in scripts:
        rel = script.relative_to(REPO_ROOT)
        print(f"⚡ Running: {rel}")
        proc = subprocess.run(["python3", str(script)], cwd=str(REPO_ROOT))
        result = {"script": str(rel), "returncode": proc.returncode}
        results.append(result)

        if proc.returncode != 0:
            print(f"❌ {rel} exited with code {proc.returncode}")
            if STOP_ON_ERROR:
                break

    return results


def run_all_scripts():
    print("\n🚀 Starting Vedas Classical Dataset Generation...\n")

    dataset_results = _run_scripts("📚 Dataset generators", DATASETS)
    if STOP_ON_ERROR and any(r["returncode"] != 0 for r in dataset_results):
        validators_results = []
    else:
        validators_results = _run_scripts("🔍 Running validators", VALIDATORS)

    summary = {
        "datasets": dataset_results,
        "validators": validators_results,
    }

    logs_dir = RAG_ROOT / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    summary_path = logs_dir / "pipeline_run_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("\n🎉 COMPLETED — Full dataset generation flow finished.")
    print(f"📄 Summary written to {summary_path.relative_to(REPO_ROOT)}\n")


if __name__ == "__main__":
    run_all_scripts()
