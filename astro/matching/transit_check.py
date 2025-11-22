"""Gochara (transit) based marriage timing assessment."""

from __future__ import annotations

import datetime
from typing import Any, Dict, Optional

try:
    import swisseph as swe  # type: ignore
except ImportError:  # pragma: no cover
    swe = None  # type: ignore

SIGN_ORDER = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

MAX_SCORE = 5


def _sign_index(sign: str) -> int:
    return SIGN_ORDER.index(sign)


def _sign_from_longitude(lon: float) -> str:
    idx = int(lon // 30) % 12
    return SIGN_ORDER[idx]


def _sidereal_longitude(jd: float, planet: int) -> float:
    result = swe.calc_ut(jd, planet)
    lon_value = result[0]
    if isinstance(lon_value, (tuple, list)):
        lon = float(lon_value[0])
    else:
        lon = float(lon_value)
    ayan = swe.get_ayanamsa_ut(jd)
    return (lon - ayan) % 360


def _current_transits() -> Optional[Dict[str, str]]:
    if swe is None:
        return None
    today = datetime.date.today()
    jd = swe.julday(today.year, today.month, today.day, 0.0)
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    transits = {}
    for name, planet_id in [
        ("jupiter", swe.JUPITER),
        ("saturn", swe.SATURN),
        ("venus", swe.VENUS),
    ]:
        lon = _sidereal_longitude(jd, planet_id)
        transits[name] = _sign_from_longitude(lon)
    return transits


def _house_offset(from_sign: str, to_sign: str) -> int:
    return ((_sign_index(to_sign) - _sign_index(from_sign)) % 12) + 1


def _chart_transit_score(chart: Dict[str, Any], transits: Dict[str, str]) -> Dict[str, Any]:
    moon_sign = chart.get("rashi", {}).get("english")
    lagna_sign = chart.get("lagna", {}).get("english")
    if not moon_sign or not lagna_sign:
        return {"score": 0.0}

    jup_offset = _house_offset(moon_sign, transits["jupiter"])
    sat_offset = _house_offset(moon_sign, transits["saturn"])
    ven_offset = _house_offset(lagna_sign, transits["venus"])

    score = 0.0
    notes = []

    if jup_offset in {2, 5, 7}:
        score += 2.0
        notes.append("Jupiter favorably placed from Moon")
    elif jup_offset in {9, 11}:
        score += 1.0
        notes.append("Jupiter mildly supportive")
    else:
        notes.append("Jupiter neutral")

    if sat_offset in {12, 1, 2}:
        score -= 0.5
        notes.append("Saturn in Sade Sati zone")
    elif sat_offset in {3, 7, 10}:
        score += 0.5
        notes.append("Saturn supportive")

    if ven_offset in {1, 5, 7, 11}:
        score += 0.5
        notes.append("Venus enhancing romance window")

    return {
        "score": round(score, 2),
        "notes": notes,
        "offsets": {
            "jupiter": jup_offset,
            "saturn": sat_offset,
            "venus": ven_offset,
        }
    }


def evaluate_transit_window(boy_chart: Dict[str, Any], girl_chart: Dict[str, Any]) -> Dict[str, Any]:
    transits = _current_transits()
    if not transits:
        return {
            "score": 0.0,
            "max_score": MAX_SCORE,
            "details": {"status": "swisseph_unavailable"},
        }

    boy = _chart_transit_score(boy_chart, transits)
    girl = _chart_transit_score(girl_chart, transits)

    total = boy["score"] + girl["score"]
    total = max(0.0, min(float(MAX_SCORE), total))

    return {
        "score": round(total, 2),
        "max_score": MAX_SCORE,
        "details": {
            "transit_signs": transits,
            "boy": boy,
            "girl": girl,
        },
    }
