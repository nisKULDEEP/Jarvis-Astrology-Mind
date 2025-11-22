"""Dasha compatibility scoring between two charts."""

from __future__ import annotations

from datetime import datetime, date
from typing import Any, Dict, Optional

SIGN_LORDS = {
    "Aries": "Mars",
    "Taurus": "Venus",
    "Gemini": "Mercury",
    "Cancer": "Moon",
    "Leo": "Sun",
    "Virgo": "Mercury",
    "Libra": "Venus",
    "Scorpio": "Mars",
    "Sagittarius": "Jupiter",
    "Capricorn": "Saturn",
    "Aquarius": "Saturn",
    "Pisces": "Jupiter",
}

PLANET_FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
}

PLANET_ENEMIES = {
    "Sun": {"Venus", "Saturn"},
    "Moon": set(),
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Venus", "Mercury"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon"},
}

PLANET_NEUTRALS = {
    "Sun": {"Mercury"},
    "Moon": {"Venus", "Saturn"},
    "Mars": {"Venus", "Saturn"},
    "Mercury": {"Mars", "Jupiter", "Saturn"},
    "Jupiter": {"Saturn"},
    "Venus": {"Mars", "Jupiter"},
    "Saturn": {"Mars", "Jupiter"},
}

MAX_SCORE = 4


def _normalize_planet_name(name: Optional[str]) -> Optional[str]:
    if not name:
        return None
    return name.split("/")[-1].strip().title()


def _current_period(periods: list[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    today = date.today()
    for period in periods:
        start = datetime.strptime(period["start"], "%Y-%m-%d").date()
        end = datetime.strptime(period["end"], "%Y-%m-%d").date()
        if start <= today <= end:
            return period
    return None


def _current_antardasha(chart: Dict[str, Any]) -> Optional[str]:
    dasha_block = chart.get("dasha", {})
    antars = dasha_block.get("antardasha", [])
    current = _current_period(antars)
    if not current:
        return None
    return _normalize_planet_name(current["planet"])  # format MD/AD


def _current_mahadasha(chart: Dict[str, Any]) -> Optional[str]:
    dasha_block = chart.get("dasha", {})
    current = dasha_block.get("current_mahadasha")
    if not current:
        current = _current_period(dasha_block.get("mahadasha", []))
    if not current:
        return None
    return _normalize_planet_name(current.get("planet"))


def _lagna_lord(chart: Dict[str, Any]) -> Optional[str]:
    lagna_sign = chart.get("lagna", {}).get("english")
    if not lagna_sign:
        return None
    return SIGN_LORDS.get(lagna_sign)


def _compat_value(running_planet: Optional[str], target_lord: Optional[str]) -> float:
    if not running_planet or not target_lord:
        return 0.0
    if running_planet == target_lord:
        return 1.0
    if target_lord in PLANET_FRIENDS.get(running_planet, set()):
        return 1.0
    if target_lord in PLANET_NEUTRALS.get(running_planet, set()):
        return 0.5
    if target_lord in PLANET_ENEMIES.get(running_planet, set()):
        return 0.0
    return 0.25


def _score_for_person(own_chart: Dict[str, Any], partner_chart: Dict[str, Any]) -> Dict[str, Any]:
    md = _current_mahadasha(own_chart)
    ad = _current_antardasha(own_chart)
    partner_lord = _lagna_lord(partner_chart)

    md_score = _compat_value(md, partner_lord)
    ad_score = _compat_value(ad, partner_lord)

    # Convert to 0-2 scale (1 point each for MD/AD)
    md_points = md_score
    ad_points = ad_score

    return {
        "md_planet": md,
        "ad_planet": ad,
        "partner_lagna_lord": partner_lord,
        "score": round(md_points + ad_points, 2),
    }


def evaluate_dasha_compatibility(boy_chart: Dict[str, Any], girl_chart: Dict[str, Any]) -> Dict[str, Any]:
    """Return compatibility score (0-4) based on running MD/AD planets."""
    boy_eval = _score_for_person(boy_chart, girl_chart)
    girl_eval = _score_for_person(girl_chart, boy_chart)

    total = boy_eval["score"] + girl_eval["score"]
    capped_total = max(0.0, min(float(MAX_SCORE), total))

    return {
        "score": round(capped_total, 2),
        "max_score": MAX_SCORE,
        "details": {
            "boy": boy_eval,
            "girl": girl_eval,
        },
    }
