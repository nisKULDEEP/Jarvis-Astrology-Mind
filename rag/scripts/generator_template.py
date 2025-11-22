import json
import os
import datetime

BASE_PROMPT = """
You must generate classical Vedic Astrology data with 95–98% accuracy.
Follow ONLY:
- BPHS (Gita Press, Santhanam)
- Saravali
- Phaladeepika
- Kalaprakasika
- Laghu Parashari
- Uttara Kalamrita

STRICT RULES:
❌ No invented Sanskrit
❌ No invented verse numbers
❌ No modern interpretations
❌ No career/finance/love predictions
❌ No KP/Nadi/Western astrology
❌ Do NOT use blogs/Youtube sources

YOU MUST:
✔ Provide Devanagari Sanskrit
✔ Provide IAST
✔ Provide literal translation
✔ Provide short classical commentary
✔ Provide chapter + verse references
✔ Follow canonical JSON schema

JSON schema:
{
  "id": "",
  "category": "",
  "work": "",
  "chapter": 0,
  "verse_start": 0,
  "verse_end": 0,
  "sanskrit": "",
  "iast": "",
  "translation": "",
  "commentary": "",
  "effects": [],
  "tags": [],
  "source_note": ""
}

You must output a VALID JSON array only.
"""


def generate_dataset(file_path, specific_task, llm_generate_fn):
    """Generate a dataset JSON file using an LLM.

    Args:
        file_path: Output JSON file path.
        specific_task: Description of what this generator must produce.
        llm_generate_fn: Callable that takes a prompt string and returns a
            JSON-formatted string.
    """

    prompt = BASE_PROMPT + "\n\nTASK:\n" + specific_task

    timestamp = datetime.datetime.utcnow().isoformat() + "Z"
    print(f"🧠 Generating: {file_path} @ {timestamp}")

    json_output = llm_generate_fn(prompt)

    # Write output
    try:
        data = json.loads(json_output)
    except Exception as exc:
        raise ValueError("❌ Model output was not valid JSON. Fix generation prompt.") from exc

    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✔ Saved: {file_path}")
