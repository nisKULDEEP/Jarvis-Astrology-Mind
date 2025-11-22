# astro/matching/marriage_transit_engine.py
"""
Comprehensive 7-planet transit engine for marriage timing assessment (Gochara).
Accurate for both boy & girl charts.
"""

from __future__ import annotations
import datetime
from typing import Dict, Any, Optional

try:
    import swisseph as swe
except ImportError:
    swe = None

SIGN_ORDER = [
    "Aries","Taurus","Gemini","Cancer","Leo","Virgo",
    "Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"
]

PLANETS = {
    "sun": swe.SUN,
    "moon": swe.MOON,
    "mars": swe.MARS,
    "mercury": swe.MERCURY,
    "jupiter": swe.JUPITER,
    "venus": swe.VENUS,
    "saturn": swe.SATURN
}

# ------------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------------

def _sign_index(sign: str) -> int:
    return SIGN_ORDER.index(sign)

def _sign_from_longitude(lon: float) -> str:
    idx = int(lon // 30) % 12
    return SIGN_ORDER[idx]

def _sidereal_longitude(jd: float, planet: int) -> float:
    pos, _ = swe.calc_ut(jd, planet)
    lon = float(pos[0])
    ayan = swe.get_ayanamsa_ut(jd)
    return (lon - ayan) % 360

def _current_transits() -> Optional[Dict[str, str]]:
    if swe is None:
        return None

    today = datetime.date.today()
    jd = swe.julday(today.year, today.month, today.day, 0.0)
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)

    transits = {}
    for name, pid in PLANETS.items():
        lon = _sidereal_longitude(jd, pid)
        transits[name] = _sign_from_longitude(lon)

    return transits


def _house_offset(from_sign: str, to_sign: str) -> int:
    return ((_sign_index(to_sign) - _sign_index(from_sign)) % 12) + 1

# ------------------------------------------------------------------
# Marriage Logic Scoring (Classical Rules)
# ------------------------------------------------------------------

def _score_jupiter(moon_sign: str, transit_sign: str) -> float:
    offset = _house_offset(moon_sign, transit_sign)

    if offset in {2, 5, 7, 11}:   # strongest marriage signals
        return 4
    if offset in {1, 3, 9}:       # supportive but not peak
        return 2
    if offset in {4, 8, 10}:      # neutral or mixed
        return 1
    return 0  # weak or delaying

def _score_venus(lagna_sign: str, transit_sign: str) -> float:
    offset = _house_offset(lagna_sign, transit_sign)
    if offset in {1,5,7,11}:  # classical romance/love houses
        return 2
    if offset in {2,3,9,10}:
        return 1
    return 0

def _score_saturn(moon_sign: str, transit_sign: str) -> float:
    offset = _house_offset(moon_sign, transit_sign)
    if offset in {12,1,2}:   # sade-sati period
        return -2
    if offset in {3,7,10}:   # supportive
        return 1
    return 0

def _score_mars(lagna_sign: str, transit_sign: str) -> float:
    offset = _house_offset(lagna_sign, transit_sign)
    if offset in {1,7,8}:   # mangal tension
        return -1
    if offset in {5,11}:    # energy/initiative
        return 1
    return 0

def _score_mercury(lagna_sign: str, transit_sign: str) -> float:
    offset = _house_offset(lagna_sign, transit_sign)
    if offset in {2,3,6}:   # communication harmony
        return 1
    return 0

def _score_sun(lagna_sign: str, transit_sign: str) -> float:
    offset = _house_offset(lagna_sign, transit_sign)
    if offset in {1,7}:  # ego/authority conflicts
        return -1
    return 0

def _score_moon(moon_sign: str, transit_sign: str) -> float:
    offset = _house_offset(moon_sign, transit_sign)
    if offset in {1,5,7}:
        return 1
    return 0

# ------------------------------------------------------------------
# Full scoring engine per chart
# ------------------------------------------------------------------

def _chart_transit_score(chart: Dict[str, Any], transits: Dict[str,str]) -> Dict[str,Any]:
    moon_sign = chart["rashi"]["english"]
    lagna_sign = chart["lagna"]["english"]

    scores = {
        "jupiter": _score_jupiter(moon_sign, transits["jupiter"]),
        "venus": _score_venus(lagna_sign, transits["venus"]),
        "saturn": _score_saturn(moon_sign, transits["saturn"]),
        "mars": _score_mars(lagna_sign, transits["mars"]),
        "mercury": _score_mercury(lagna_sign, transits["mercury"]),
        "sun": _score_sun(lagna_sign, transits["sun"]),
        "moon": _score_moon(moon_sign, transits["moon"]),
    }

    # Weighted total: Jupiter(40), Venus(20), Saturn(20), others(20)
    total = (
        scores["jupiter"] * 0.4 +
        scores["venus"] * 0.2 +
        scores["saturn"] * 0.2 +
        (scores["mars"] + scores["mercury"] + scores["sun"] + scores["moon"]) * (0.2 / 4)
    )

    return {
        "raw_scores": scores,
        "weighted_score": round(total, 2),
    }

# ------------------------------------------------------------------
# Public API
# ------------------------------------------------------------------

def evaluate_marriage_transit_window(
    boy_chart: Dict[str,Any],
    girl_chart: Dict[str,Any]
) -> Dict[str,Any]:

    transits = _current_transits()
    if not transits:
        return {
            "score": 0.0,
            "max_score": 10,
            "details": {"status": "swisseph_unavailable"},
        }

    boy = _chart_transit_score(boy_chart, transits)
    girl = _chart_transit_score(girl_chart, transits)

    combined = boy["weighted_score"] + girl["weighted_score"]
    combined = max(0.0, min(10.0, combined))

    return {
        "score": round(combined, 2),
        "max_score": 10,
        "transit_signs": transits,
        "boy": boy,
        "girl": girl,
        "verdict": _marriage_verdict(combined)
    }

def _marriage_verdict(score: float) -> str:
    if score >= 8:
        return "Excellent Marriage Window"
    if score >= 6:
        return "Very Good Window"
    if score >= 4:
        return "Moderate – Needs Remedies"
    if score >= 2:
        return "Weak Period"
    return "Not Recommended"
