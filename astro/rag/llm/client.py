# astro/rag/llm/client.py
import os
import json
from typing import List, Dict, Any, Optional

OPENAI_MODE = os.environ.get("RAG_OPENAI_MODE", "stub")  # "stub" or "openai"

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", None)
if OPENAI_MODE == "openai" and not OPENAI_API_KEY:
    raise RuntimeError("Set OPENAI_API_KEY env var or use stub mode.")

# If you use openai, we keep imports local to avoid hard dependency when stub used.
def _call_openai_chat(prompt: str, max_tokens: int = 1500) -> str:
    import openai
    openai.api_key = OPENAI_API_KEY
    resp = openai.ChatCompletion.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role":"system", "content": "You are a strict JSON generator for classical Sanskrit texts. Do not invent verses."},
                  {"role":"user", "content": prompt}],
        max_tokens=max_tokens,
        temperature=0.0
    )
    # safe return
    return resp["choices"][0]["message"]["content"]

def _stub_response(task_config: Dict[str, Any], search_results: List[Dict]) -> str:
    """
    Deterministic, small JSON: good for local testing.
    If search_results present, fill sanskrit with the snippet.
    """
    records = []
    # create a single record per task for stub testing
    rec = {
        "id": task_config.get("stub_id", "stub_record_1"),
        "name_en": task_config.get("name_en", "Stub Name"),
        "name_hi": task_config.get("name_hi", "स्टब"),
        "sanskrit": None,
        "iast": None,
        "translation_en": None,
        "translation_hi": None,
        "source": task_config.get("source", "BPHS"),
        "work": task_config.get("work", task_config.get("source", "BPHS")),
        "chapter": task_config.get("chapter", None),
        "verse_numbers": None,
        "reference": None,
        "source_text_refs": [],
        "commentary_en": "STUB: generated from available snippets.",
        "commentary_hi": "स्टब टिप्पणी।",
        "effects": ["stub effect 1", "stub effect 2"],
        "do": ["do stub"],
        "avoid": ["avoid stub"],
        "tags": ["stub"],
        "keywords": ["stub"],
        "notes": {"need_source": False, "extracted_from": "stub"},
        "confidence": 0.2
    }
    if search_results:
        rec["sanskrit"] = search_results[0]["snippet"][:800]
        rec["source_text_refs"] = [search_results[0]["filename"]]
        rec["notes"]["extracted_from"] = search_results[0]["filename"]
        rec["confidence"] = 0.9
    records.append(rec)
    return json.dumps(records, ensure_ascii=False, indent=2)

def build_prompt(task_config: Dict, search_results: List[Dict]) -> str:
    """
    Build the LLM prompt. VERY strict: model must *only* use the candidate verses present in search_results.
    """
    header = [
        "You are given:",
        "- A strict JSON schema (only output valid JSON array).",
        "- A list of candidate verse snippets extracted verbatim from a curated corpus. You MUST use only those snippets as the source of any Sanskrit/verse text and any verse reference numbers.",
        "- If no candidate snippets exist, DO NOT fabricate Sanskrit or verse numbers. Set 'sanskrit' to null and set notes.need_source:true and put any interpretive text only into 'commentary_en' and 'commentary_hi'.",
        "",
        "Schema (abbreviated): id, name_en, name_hi, sanskrit, iast, translation_en, translation_hi, source, work, chapter, verse_numbers, reference, source_text_refs, commentary_en, commentary_hi, effects, do, avoid, tags, keywords, notes {need_source}, confidence",
        "",
        "Task: " + task_config.get("task_description", "No task description provided."),
        "",
        "Candidate snippets (verbatim):"
    ]
    snippets = []
    for i, s in enumerate(search_results, start=1):
        snippets.append(f"--- SNIPPET {i} ---\nFILENAME: {s.get('filename')}\nLOCATION_HINT: {s.get('location_hint')}\nTEXT:\n{s.get('snippet')}\n")
    if not snippets:
        snippets = ["(NO SNIPPETS FOUND)"]
    footer = [
        "",
        "INSTRUCTIONS (READ CAREFULLY):",
        "1) Output only one JSON array containing records exactly matching the schema. No additional text.",
        "2) For any 'sanskrit' field, copy only from candidate snippets. If no snippet exists, set sanskrit:null and iast:null.",
        "3) For translation_en/hi and commentary, you MAY paraphrase/translate the provided snippets, but do not invent verse numbers or claim canonical references unless they appear verbatim in source_text_refs.",
        "4) Provide conservative 'effects', 'do', and 'avoid' bullets derived from verse/commentary. Use classical vocabulary only (e.g., dhana, artha, raksha, yuddha, yoga, etc.).",
        "5) Set 'confidence' between 0.0 and 1.0 (0.9 or higher if a verbatim snippet was used).",
        "6) If multiple candidate snippets exist, you may create multiple records, but ensure unique 'id' fields (snake_case).",
        "",
        "Return only JSON now."
    ]
    return "\n".join(header + snippets + footer)

def generate_records(task_config: Dict[str, Any], search_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Main entry point for generator_template to call.
    - If OPENAI_MODE == "stub" => returns deterministic stub JSON.
    - If OPENAI_MODE == "openai" => calls OpenAI with a strict prompt and returns parsed JSON.
    """
    if OPENAI_MODE == "stub":
        s = _stub_response(task_config, search_results)
        try:
            parsed = json.loads(s)
            return parsed
        except Exception as e:
            raise RuntimeError(f"Stub produced invalid JSON: {e}")
    else:
        prompt = build_prompt(task_config, search_results)
        raw = _call_openai_chat(prompt, max_tokens=3000)
        # Model might return extraneous text; extract first JSON array
        raw_str = raw.strip()
        # Try to find the first '[' occurrence and parse JSON from there
        first_bracket = raw_str.find('[')
        if first_bracket != -1:
            json_part = raw_str[first_bracket:]
        else:
            json_part = raw_str
        try:
            parsed = json.loads(json_part)
            return parsed
        except Exception as e:
            # Return helpful error
            raise RuntimeError(f"LLM response JSON parsing failed: {e}\n\nRAW:\n{raw_str[:1000]}")
