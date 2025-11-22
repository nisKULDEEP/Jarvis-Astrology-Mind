"""
Unified Gemini Summary Generator
Returns Pandit-Ji style Hindi + English WhatsApp summaries.
"""

import json
import re
from typing import Dict, List, Optional

from .ai_orchestrator import marriage_summary


def generate_marriage_summary(report: Dict) -> Dict[str, str]:
    """Return Pandit summary in both languages (AI-first, fallback-safe)."""

    summary = _invoke_ai_summary(report)
    if summary:
        return summary

    hindi_fallback = generate_fallback_summary(report)
    english_fallback = generate_english_summary(report, hindi_source=hindi_fallback)
    return {
        "hindi": hindi_fallback.strip(),
        "english": english_fallback.strip(),
    }


def _invoke_ai_summary(report: Dict) -> Optional[Dict[str, str]]:
    """Call Gemini prompt expecting bilingual JSON and parse output."""

    try:
        result = marriage_summary(report)
    except Exception as exc:
        print("ERROR in generate_marriage_summary (ai call):", exc)
        return None

    text = (result or {}).get("text")
    if not text:
        return None

    parsed = _extract_json_blocks(text)
    if not parsed:
        return None

    hindi = parsed.get("hindi")
    english = parsed.get("english")
    if hindi and english:
        return {"hindi": hindi.strip(), "english": english.strip()}

    return None


def _extract_json_blocks(payload: str) -> Optional[Dict[str, str]]:
    """Try to parse JSON from raw model text (handles fenced code blocks)."""

    cleaned = payload.strip()
    code_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.S)
    if code_match:
        cleaned = code_match.group(1)

    brace_match = re.search(r"\{.*\}", cleaned, re.S)
    if brace_match:
        cleaned = brace_match.group(0)

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return None

    if isinstance(data, dict):
        return data
    return None


def generate_fallback_summary(report: Dict) -> str:
    """Simple Hindi fallback when AI output fails."""

    score = report["scores"]["guna_score_36"]
    verdict = report["verdict"]["guna_verdict"]

    boy = report["couple"]["boy_rashi"]
    girl = report["couple"]["girl_rashi"]
    bn = report["couple"]["boy_nakshatra"]
    gn = report["couple"]["girl_nakshatra"]

    summary = f"""
🙏 नमस्कार,

आपकी कुंडलियों का विवाह मिलान पूरा हुआ है।

📌 लड़के की राशि: {boy}
📌 लड़की की राशि: {girl}
📌 लड़के का नक्षत्र: {bn}
📌 लड़की का नक्षत्र: {gn}

⭐ कुल गुण: {score}/36  
📝 निष्कर्ष: {verdict}
"""

    upto = report.get("remedies", [])
    if upto:
        summary += "\n\n🔯 **उपाय:**\n"
        for r in upto:
            label = (r.get("type", "उपाय") or "उपाय").replace("_", " ")
            summary += f"• {label}: " + "; ".join(r.get("remedies", [])) + "\n"

    return summary.strip()


def generate_english_summary(report: Dict, hindi_source: str | None = None) -> str:
    """Lightweight English brief derived from structured report."""

    couple = report.get("couple", {})
    scores = report.get("scores", {})
    verdict = report.get("verdict", {})
    final_scorecard = scores.get("final_scorecard", {}) or {}
    advanced = report.get("advanced_analysis", {}) or {}

    guna_score = scores.get("guna_score_36")
    verdict_text = verdict.get("guna_verdict")
    total_100 = final_scorecard.get("total_out_of_100")
    classification = final_scorecard.get("classification")

    lines: List[str] = []
    lines.append("Namaste! Your detailed compatibility review is ready.")

    boy_rashi = couple.get("boy_rashi")
    girl_rashi = couple.get("girl_rashi")
    boy_nak = couple.get("boy_nakshatra")
    girl_nak = couple.get("girl_nakshatra")
    if boy_rashi or girl_rashi:
        lines.append(
            f"Boy's rashi: {boy_rashi or '-'} | Girl's rashi: {girl_rashi or '-'}"
        )
    if boy_nak or girl_nak:
        lines.append(
            f"Nakshatra pairing: {boy_nak or '-'} with {girl_nak or '-'}"
        )

    if guna_score is not None:
        verdict_clause = f" ({verdict_text})" if verdict_text else ""
        lines.append(f"Guṇa matching score: {guna_score}/36{verdict_clause}.")

    if total_100 is not None:
        class_clause = f" ({classification})" if classification else ""
        lines.append(f"Expanded 100-point score: {total_100}/100{class_clause}.")

    component_lines = []
    components = final_scorecard.get("components") or {}
    for label, value in components.items():
        readable = label.replace("_", " ").replace("guna", "Guna").title()
        component_lines.append(f"- {readable}: {value}")
    if component_lines:
        lines.append("Key weighted highlights:")
        lines.extend(component_lines)

    navamsa = advanced.get("navamsa", {})
    if navamsa.get("score") is not None:
        lines.append(
            f"Navamsa harmony contributes {navamsa['score']}/{navamsa.get('max_score', 20)} points."
        )

    dasha = advanced.get("dasha", {})
    if dasha.get("score") is not None:
        lines.append(
            f"Dasha alignment adds {dasha['score']}/{dasha.get('max_score', 10)} toward longevity."
        )

    remedies = report.get("remedies") or []
    if remedies:
        lines.append("Recommended remedies:")
        for rem in remedies:
            rem_type = rem.get("type", "General")
            actions = "; ".join(rem.get("remedies", []))
            lines.append(f"- {rem_type}: {actions}")

    lines.append("May Mahadev and Maa Parvati bless this union with steadiness and joy.")

    if not any(line.strip() for line in lines) and hindi_source:
        return hindi_source

    return "\n".join(line for line in lines if line)
