"""Rajju matching helper."""

from __future__ import annotations

from typing import Dict

RAJJU_MAP = {
    "Ashwini": "Siro",
    "Ashlesha": "Siro",
    "Magha": "Siro",
    "Jyeshtha": "Siro",
    "Moola": "Siro",
    "Revati": "Siro",
    "Bharani": "Kanta",
    "Pushya": "Kanta",
    "Purva Phalguni": "Kanta",
    "Anuradha": "Kanta",
    "Purva Ashadha": "Kanta",
    "Uttara Bhadrapada": "Kanta",
    "Krittika": "Nabhi",
    "Chitra": "Nabhi",
    "Uttara Phalguni": "Nabhi",
    "Vishakha": "Nabhi",
    "Uttara Ashadha": "Nabhi",
    "Shatabhisha": "Nabhi",
    "Rohini": "Kati",
    "Swati": "Kati",
    "Hasta": "Kati",
    "Shravana": "Kati",
    "Dhanishta": "Kati",
    "Purva Bhadrapada": "Kati",
    "Mrigashirsha": "Pada",
    "Ardra": "Pada",
    "Punarvasu": "Pada",
}

MAX_SCORE = 3


def _rajju_for_chart(chart: Dict) -> str:
    nak = chart.get("nakshatra", {}).get("english")
    if not nak:
        return "Unknown"
    return RAJJU_MAP.get(nak, "Unknown")


def evaluate_rajju(boy_chart: Dict, girl_chart: Dict) -> Dict[str, any]:
    boy_rajju = _rajju_for_chart(boy_chart)
    girl_rajju = _rajju_for_chart(girl_chart)

    same = boy_rajju == girl_rajju and boy_rajju != "Unknown"
    score = 0 if same else MAX_SCORE

    severity = "high" if same else "none"

    return {
        "score": score,
        "max_score": MAX_SCORE,
        "details": {
            "boy_rajju": boy_rajju,
            "girl_rajju": girl_rajju,
            "same_rajju": same,
            "severity": severity,
        }
    }
