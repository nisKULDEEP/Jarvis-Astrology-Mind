"""
generate_daily_summary.py

Daily Prediction AI Layer (Pandit-style, RAG-augmented).

This file contains:
- STRICT_DAILY_SUMMARY_PROMPT (pandit-grade)
- build_daily_prompt() → merges Panchang + Transit + Rules + RAG
- generate_daily_summary() → final call to ai_orchestrator

The LLM must NEVER decide the astrology.
All predictions come from deterministic rule engine + RAG.
LLM only formats & narrates.
"""

from __future__ import annotations
import json
from datetime import date
from typing import Any, Dict, List, Optional

from astro.toon import to_toon
from astro.ai.ai_orchestrator import call_llm
from astro.chart.charts import get_chart
from astro.panchang.panchang import get_panchang
from astro.chart.transits import get_today_transits
from astro.prediction.rules_engine import generate_daily_rules
from astro.rag.retriever import query as rag_query

DEFAULT_LOCATION = "New Delhi, India"


# ---------------------------------------------------------------------------
# STRICT DAILY SUMMARY PROMPT
# ---------------------------------------------------------------------------

STRICT_DAILY_SUMMARY_PROMPT = """
You are **Pandit Ji**, a senior Vedic astrologer with 40+ years of experience.
You MUST follow EXACT instructions. DO NOT hallucinate or invent predictions.

You will receive:
- Panchang data (today’s cosmic environment)
- Kundali chart (birth-based personality)
- Transit data (today’s planetary positions)
- Deterministic rule-engine output
- RAG references from classical texts (citations)
- You MUST merge all of these into a single prediction.

--------------------------------------------
### 🚫 ABSOLUTE RULES (DO NOT VIOLATE)
--------------------------------------------
1. **DO NOT create your own astrology logic.**
2. **Use ONLY the rule-engine insights + RAG classical rules.**
3. **NEVER add new predictions beyond provided rules.**
4. **Every insight must come from:**
      ✔ Deterministic rule-engine  
      ✔ Panchang (tithi, nakshatra, yoga, karana)  
      ✔ Transit engine  
      ✔ RAG hits (from BPHS, Phaladeepika, Saravali, Kalaprakasika, etc.)  
5. **Include ALL citations** under `"citations"` key.
6. Must output EXACT JSON shape.

--------------------------------------------
### REQUIRED OUTPUT JSON SHAPE
--------------------------------------------
Respond with **ONLY** this JSON (no prose outside JSON):

{
  "hindi": {
      "summary": "...",
      "mood": [...],
      "career": [...],
      "finance": [...],
      "relationships": [...],
      "health": [...],
      "spiritual": [...],
      "today_do": [...],
      "today_avoid": [...],
      "remedies": [...]
  },
  "english": {
      "summary": "...",
      "mood": [...],
      "career": [...],
      "finance": [...],
      "relationships": [...],
      "health": [...],
      "spiritual": [...],
      "today_do": [...],
      "today_avoid": [...],
      "remedies": [...]
  },
  "citations": [
      {
        "source": "BPHS / Phaladeepika / Saravali / Kalaprakasika / Laghu Parashari",
        "text": "Exact referenced text excerpt used",
        "why_used": "Which prediction line this citation supported"
      }
  ],
    "raw_rule_hits": { ... },   # JSON of the rule engine raw hits
    "rag_references": [ { "id","namespace","source_ref","sanskrit","translation" } ],
    "confidence": 0-100
}

--------------------------------------------
### WRITING RULES
--------------------------------------------
- Hindi section must be PURE Devanagari with Pandit-Ji tone.
- English section must be clear and concise (WhatsApp-friendly).
- DO NOT add fear. DO NOT add extreme statements.
- Combine duplicate rules into one clean line.
- If a section has no rules, output empty list `[]`.
- Use RAG excerpts **verbatim** wherever possible.

--------------------------------------------
### INPUT DATA (TOON format)
--------------------------------------------

PANCHANGE_TOON:
{panchang_toon}

KUNDALI_TOON:
{kundali_toon}

TRANSIT_TOON:
{transit_toon}

RULE_ENGINE_TOON:
{rules_toon}

RAG_REFERENCES:
{rag_toon}

--------------------------------------------
### TASK
--------------------------------------------
1. Merge all rule-based insights into structured categories.
2. Add RAG shastra references (citations).
3. Produce polished Hindi + English predictions.
4. Output ONLY the final JSON above (MANDATORY).
"""

# ---------------------------------------------------------------------------
# Build prompt function
# ---------------------------------------------------------------------------

def build_daily_prompt(
    kundali: Dict[str, Any],
    panchang: Dict[str, Any],
    transit: Dict[str, Any],
    rules: Dict[str, List[str]],
    rag_hits: List[Dict[str, Any]]
) -> str:
    """
    Build strict prompt by injecting TOON-encoded data.
    """
    prompt = STRICT_DAILY_SUMMARY_PROMPT
    replacements = {
        "{kundali_toon}": to_toon(kundali),
        "{panchang_toon}": to_toon(panchang),
        "{transit_toon}": to_toon(transit),
        "{rules_toon}": to_toon(rules),
        "{rag_toon}": to_toon(rag_hits),
    }
    for placeholder, value in replacements.items():
        prompt = prompt.replace(placeholder, value)
    return prompt


# ---------------------------------------------------------------------------
# Public main function
# ---------------------------------------------------------------------------

def generate_daily_summary(
    kundali: Dict[str, Any],
    panchang: Dict[str, Any],
    transit: Dict[str, Any],
    rules: Dict[str, Any],
    rag_hits: List[Dict[str, Any]],
    prefer_fast: bool = False
) -> Dict[str, Any]:
    """
    Main daily prediction generator.
    Calls Gemini via ai_orchestrator with strict prompt.
    """

    prompt = build_daily_prompt(kundali, panchang, transit, rules, rag_hits)

    resp = call_llm(
        purpose="daily_summary",
        payload={"prompt": prompt},
        model_override="gemini-1.5-pro-latest",  # strong reasoning
        use_toon=False,
        prefer_fast=prefer_fast
    )

    return resp


# ---------------------------------------------------------------------------
# Helper utilities for orchestration
# ---------------------------------------------------------------------------




def _normalize_panchang_for_rules(panchang: Dict[str, Any]) -> Dict[str, Any]:
    """Convert raw panchang payload to the structure expected by rules engine."""
    return {
        "tithi": {
            "name": panchang.get("tithi_name"),
            "index": panchang.get("tithi"),
            "paksha": panchang.get("paksha"),
        },
        "nakshatra": {
            "name": panchang.get("nakshatra_name"),
            "index": panchang.get("nakshatra"),
        },
        "yoga": {
            "name": panchang.get("yoga_name"),
            "index": panchang.get("yoga"),
        },
        "karana": {
            "name": panchang.get("karana_name"),
            "index": panchang.get("karana"),
        },
        "rahu_kaal": panchang.get("rahu_kaal"),
        "yamaganda": panchang.get("yamaganda"),
        "gulika": panchang.get("gulika_kaal"),
        "abhijit_muhurta": panchang.get("abhijit_muhurta"),
    }


def _build_rag_queries(
    kundali: Dict[str, Any],
    panchang: Dict[str, Any],
    transit: Dict[str, Any]
) -> List[str]:
    """Generate a compact list of RAG search prompts for the daily context."""
    queries: List[str] = []

    tithi_name = panchang.get("tithi_name")
    nak_name = panchang.get("nakshatra_name")
    yoga_name = panchang.get("yoga_name")
    karana_name = panchang.get("karana_name")

    if tithi_name:
        queries.append(f"Kalaprakasika guidance for {tithi_name} tithi")
    if nak_name:
        queries.append(f"Saravali mood rules for {nak_name} nakshatra")
    if yoga_name:
        queries.append(f"Kalaprakasika {yoga_name} yoga daily effects")
    if karana_name:
        queries.append(f"Kalaprakasika {karana_name} karana recommendations")

    transits = transit.get("transits", {})
    moon_sign = transits.get("moon", {}).get("sign")
    sun_sign = transits.get("sun", {}).get("sign")
    rahu_house = transits.get("rahu", {}).get("house_from_lagna")

    if moon_sign:
        queries.append(f"Saravali Moon in {moon_sign} emotional guidance")
    if sun_sign:
        queries.append(f"Phaladeepika Sun in {sun_sign} career effects")
    if rahu_house:
        queries.append(f"Laghu Parashari Rahu in house {rahu_house} remedies")

    # Dedupe while preserving order
    seen = set()
    ordered = []
    for q in queries:
        if q not in seen:
            seen.add(q)
            ordered.append(q)
    return ordered


def _gather_rag_hits(queries: List[str], top_k: int = 3) -> List[Dict[str, Any]]:
    hits: List[Dict[str, Any]] = []
    for q in queries:
        try:
            res = rag_query(q, top_k=top_k)
        except Exception as exc:  # pragma: no cover - defensive
            hits.append({"query": q, "error": str(exc)})
            continue
        for item in res:
            meta = item.get("meta", {})
            hits.append({
                "query": q,
                "text": item.get("text"),
                "score": item.get("score"),
                "source": meta.get("source") or meta.get("path"),
                "chunk_index": meta.get("chunk_index"),
            })
    return hits


def generate_daily_summary_for_user(
    kundali: Optional[Dict[str, Any]] = None,
    dob: Optional[str] = None,
    birth_time: Optional[str] = None,
    birth_place: Optional[Any] = None,
    prefer_fast: bool = False,
) -> Dict[str, Any]:
    """High-level orchestrator that prepares data and calls the LLM formatter."""
    try:
        if kundali is None:
            if not (dob and birth_time and birth_place):
                return {
                    "status": "error",
                    "error": "Provide kundali or (dob, birth_time, birth_place)",
                }
            kundali = get_chart(dob, birth_time, birth_place)

        location = birth_place or kundali.get("birth_place") or DEFAULT_LOCATION
        today = date.today().isoformat()
        panchang = get_panchang(today, location)
        transit = get_today_transits(kundali)
        panchang = get_panchang(today, location)
        transit = get_today_transits(kundali)
        
        panchang_rules = _normalize_panchang_for_rules(panchang)
        rules = generate_daily_rules(kundali, panchang_rules, transit)

        rag_queries = _build_rag_queries(kundali, panchang, transit)
        rag_hits = _gather_rag_hits(rag_queries, top_k=3)

        llm_resp = generate_daily_summary(
            kundali=kundali,
            panchang=panchang,
            transit=transit,
            rules=rules,
            rag_hits=rag_hits,
            prefer_fast=prefer_fast,
        )

        if llm_resp.get("error"):
            return {"status": "error", "error": llm_resp["error"]}

        summary_text = llm_resp.get("text")
        structured = None
        if summary_text:
            try:
                structured = json.loads(summary_text)
            except json.JSONDecodeError:
                structured = None

        return {
            "status": "success",
            "summary": structured or summary_text,
            "raw_text": summary_text if structured is not None else None,
            "model": llm_resp.get("model"),
            "context": {
                "kundali": kundali,
                "panchang": panchang,
                "transit": transit,
                "rules": rules,
                "rag_hits": rag_hits,
            },
        }

    except Exception as exc:  # pragma: no cover - runtime safety
        return {"status": "error", "error": str(exc)}
