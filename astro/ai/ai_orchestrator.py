"""
ai_orchestrator.py

Central helper for all LLM usage in Jarvis:
- model selection (based on purpose)
- prompt templates registry
- TOON encoding option
- call + retry + fallback handling
- returns raw text (or structured dict if needed)

Usage:
  from astro.ai_orchestrator import call_llm, get_prompt_template

  resp = call_llm(purpose="marriage_summary", payload={...}, use_toon=True)
"""

import os
import time
from typing import Any, Dict, Optional
from dotenv import load_dotenv
from google import genai

from astro.toon import to_toon

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DEFAULT_MODEL = os.getenv("JARVIS_DEFAULT_MODEL", "gemini-2.0-flash-thinking-exp")

# initialize client once
_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

# ------------------------------
# Model / purpose mapping
# ------------------------------
# Choose model based on the task. You can change these later.
MODEL_MAP = {
    "pandit_summary_high": "gemini-1.5-pro-latest",          # high quality reasoning
    "pandit_summary_fast": "gemini-1.5-flash-latest",       # cheaper/faster
    "marriage_summary": "gemini-2.0-flash-thinking-exp",    # recommended for complex reasoning
    "raga_search": "gemini-1.5-flash-latest",
    "free_flow_chat": "gemini-1.5-flash-latest",
    "structured_output": "gemini-2.0-flash-thinking-exp"
}

# ------------------------------
# Prompt templates registry
# ------------------------------
PROMPT_TEMPLATES = {
    "daily_summary": "{prompt}",
        "marriage_summary": """
You are a senior Hindu Vedic astrologer (Pandit Ji).
You will receive structured astrological data in TOON format.
DO NOT output TOON or raw JSON.

BOY_CHART_TOON:
{boy_toon}

GIRL_CHART_TOON:
{girl_toon}

MATCH_TOON:
{match_toon}

REMEDIES_TOON:
{upay_toon}

Task:
Generate a Pandit-style marriage report in TWO LANGUAGES.
Respond STRICTLY as JSON with this shape (no prose outside JSON):
{{
    "hindi": "...",
    "english": "..."
}}

Requirements:
1) Hindi block must be pure Devanagari sentences (no English words except unavoidable proper nouns). Include blessing, guna verdict summary, strengths/risks, remedies, and final aashirvaad.
2) English block should be concise (3–6 short paragraphs) summarizing the same insights for busy readers.
3) Both blocks should mention guna score, navamsa/dasha/transit highlights, and remedies if present.
4) Keep total response under 500 words combined.

Tone: respectful, warm, traditional.
""",

    "kundali_explain": """
You are a learned Vedic astrologer.
You are given one person's chart in TOON format.

CHART:
{chart_toon}

Task:
Explain this kundali in Hindi:
- short summary (2 lines)
- major yogas and impact (3–6 bullets)
- doshas (if any) and simple remedies
- one actionable daily practice for the user.

Tone: clear, non-alarmist, pandit style. Keep it WhatsApp-friendly.
""",

    "free_flow": """
You are a friendly Pandit-style assistant. Respond in Hindi unless user asked English.
User Query:
{user_text}

Context (if present):
{context_toon}

Answer succinctly, cite verses/quotes if relevant, provide an up to 2-line remedy if user asked for problem-solving.
""",

    "structured_extract": """
You receive TOON content: {toon}
Extract and return a JSON-like answer with keys:
- summary (string)
- important_points (list)
- recommended_upay (list)
Respond only as plain text (no extra commentary).
"""
}

# ------------------------------
# Helper: select model
# ------------------------------
def select_model(purpose: str, prefer_fast: bool = False) -> str:
    if purpose in MODEL_MAP:
        # prefer fast model if requested
        if prefer_fast:
            if "flash" in MODEL_MAP[purpose]:
                return MODEL_MAP[purpose]
            # fallback to the flash variant where reasonable
            return MODEL_MAP.get("pandit_summary_fast", DEFAULT_MODEL)
        return MODEL_MAP[purpose]
    return DEFAULT_MODEL

# ------------------------------
# Low-level call wrapper
# ------------------------------
def _generate_with_model(prompt: str, model: str, max_retries: int = 2, timeout_sec: int = 20) -> str:
    if not _client:
        raise EnvironmentError("GEMINI_API_KEY not configured. Set GEMINI_API_KEY in .env")
    last_exc = None
    for attempt in range(max_retries + 1):
        try:
            resp = _client.models.generate_content(model=model, contents=prompt)
            # response.text should be the text
            return resp.text if hasattr(resp, "text") else str(resp)
        except Exception as e:
            last_exc = e
            # exponential backoff
            time.sleep(1.5 ** attempt)
    # if all retries exhausted, re-raise last exception
    raise last_exc

# ------------------------------
# Public API: call_llm
# ------------------------------
def call_llm(
    purpose: str,
    payload: Dict[str, Any],
    use_toon: bool = True,
    prefer_fast: bool = False,
    model_override: Optional[str] = None,
    max_retries: int = 2
) -> Dict[str, Any]:
    """
    Main entrypoint for other modules.

    Args:
      purpose: key in PROMPT_TEMPLATES (e.g., 'marriage_summary', 'kundali_explain')
      payload: dict with required keys depending on purpose
      use_toon: whether to compress big objects with TOON
      prefer_fast: prefer flash/fast model
      model_override: if provided, use this model
      max_retries: LLM retries

    Returns:
      dict with keys: { "text": str, "model": str, "tokens_est": Optional[int] }
    """
    # choose model
    model = model_override or select_model(purpose, prefer_fast=prefer_fast)

    # build prompt from template
    template = PROMPT_TEMPLATES.get(purpose)
    if not template:
        raise ValueError(f"No prompt template for purpose='{purpose}'")

    # prepare TOON strings if required
    # payload keys might be: boy_chart, girl_chart, match, upay, chart, user_text, context
    payload_copy = dict(payload)  # shallow copy
    toon_values = {}

    if use_toon:
        for k, v in payload_copy.items():
            # compress only large structures or keys that are likely dict/list
            if isinstance(v, (dict, list)):
                toon_values[k] = to_toon(v)
            else:
                toon_values[k] = v
    else:
        toon_values = payload_copy

    # format template – it expects specific variable names; tolerate both styles
    fmt_map = {
        "boy_toon": toon_values.get("boy_chart") or toon_values.get("boy") or toon_values.get("boy_toon", ""),
        "girl_toon": toon_values.get("girl_chart") or toon_values.get("girl") or toon_values.get("girl_toon", ""),
        "match_toon": toon_values.get("match") or toon_values.get("match_toon", ""),
        "upay_toon": toon_values.get("upay") or toon_values.get("remedies") or toon_values.get("upay_toon", ""),
        "chart_toon": toon_values.get("chart") or toon_values.get("chart_toon", ""),
        "user_text": payload_copy.get("user_text", ""),
        "context_toon": toon_values.get("context") or toon_values.get("context_toon", ""),
        "toon": toon_values.get("toon", ""),
        "prompt": payload_copy.get("prompt", ""),
    }

    prompt = template.format(**fmt_map)

    # call model
    try:
        text = _generate_with_model(prompt, model, max_retries=max_retries)
        return {"text": text, "model": model}
    except Exception as e:
        # fallback: return an error and allow caller to use their own fallback
        return {"text": None, "error": str(e), "model": model}

# ------------------------------
# Small helper: quick wrappers
# ------------------------------
def marriage_summary(report: Dict, prefer_fast: bool = False):
    return call_llm(
        "marriage_summary",
         payload={"report": report},
        use_toon=True,
        prefer_fast=prefer_fast
    )

def kundali_explain(chart: Dict, prefer_fast: bool = False):
    return call_llm(
        "kundali_explain",
        payload={"chart": chart},
        use_toon=True,
        prefer_fast=prefer_fast
    )

def free_flow(user_text: str, context: Optional[Dict] = None, prefer_fast: bool = True):
    return call_llm(
        "free_flow",
        payload={"user_text": user_text, "context": context or {}},
        use_toon=False,   # free-flow user message: keep plain text
        prefer_fast=prefer_fast
    )
