# astro/chart/transits.py

"""
DAILY TRANSIT ENGINE (GOCHAR)
-----------------------------

This module computes the TRUE REAL-TIME PLANETARY TRANSITS
for today's date using PySwisseph (Lahiri Ayanamsa).

Output is simplified into a structure required by:
    - rules_engine.py
    - RAG retriever
    - AI daily summary generator

Planets tracked:
    - Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu

For each planet:
    → Transit sign
    → Transit house from Lagna
    → Transit house from Moon
    → Nakshatra & Pada
    → Retrograde status
    → Aspects
"""

from __future__ import annotations
import datetime
from typing import Dict, Any, Optional, List

try:
    import swisseph as swe
except ImportError:
    swe = None

from astro.panchang.panchang import NAKSHATRA_NAMES

# -----------------------------------------
# CONSTANTS
# -----------------------------------------

SIGN_ORDER = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

PLANET_IDS = {
    "sun": swe.SUN,
    "moon": swe.MOON,
    "mars": swe.MARS,
    "mercury": swe.MERCURY,
    "jupiter": swe.JUPITER,
    "venus": swe.VENUS,
    "saturn": swe.SATURN,
    "rahu": swe.TRUE_NODE,       # True Node for accuracy
    "ketu": swe.TRUE_NODE        # Ketu = 180° opposite Rahu
}

# Aspects (Vedic) - House offsets
ASPECTS_MAP = {
    "mars": [4, 7, 8],
    "jupiter": [5, 7, 9],
    "saturn": [3, 7, 10],
    "rahu": [5, 7, 9],
    "ketu": [5, 7, 9],
    "sun": [7],
    "moon": [7],
    "mercury": [7],
    "venus": [7]
}

# -----------------------------------------
# HELPERS
# -----------------------------------------

def _sign_from_longitude(lon: float) -> str:
    idx = int(lon // 30) % 12
    return SIGN_ORDER[idx]

def _sidereal_longitude_speed(jd: float, planet: str) -> tuple[float, float]:
    """Get Lahiri sidereal longitude and speed for any planet."""
    if planet == "ketu":
        # Ketu = Rahu + 180°
        pos, _ = swe.calc_ut(jd, swe.TRUE_NODE)
        lon = (float(pos[0]) + 180.0) % 360
        speed = float(pos[3]) # Speed of Rahu
        # Ketu speed is same as Rahu (nodes move backwards usually)
    else:
        pos, _ = swe.calc_ut(jd, PLANET_IDS[planet])
        lon = float(pos[0])
        speed = float(pos[3])

    ayan = swe.get_ayanamsa_ut(jd)
    return (lon - ayan) % 360, speed

def _house_offset(from_sign: str, to_sign: str) -> int:
    """Return houses 1–12 between two signs."""
    i1 = SIGN_ORDER.index(from_sign)
    i2 = SIGN_ORDER.index(to_sign)
    return ((i2 - i1) % 12) + 1

def _calculate_nakshatra(lon: float) -> tuple[int, int, str]:
    """Return (nak_index, pada, nak_name)."""
    nak_len = 360 / 27
    idx = int(lon // nak_len)
    rem = lon % nak_len
    pada = int(rem // (nak_len / 4)) + 1
    return idx + 1, pada, NAKSHATRA_NAMES[idx]

def _get_aspects(planet: str, current_sign: str) -> List[str]:
    """Return list of signs aspected by the planet."""
    aspects = []
    offsets = ASPECTS_MAP.get(planet, [7])
    curr_idx = SIGN_ORDER.index(current_sign)
    
    for off in offsets:
        target_idx = (curr_idx + off - 1) % 12
        aspects.append(SIGN_ORDER[target_idx])
    return aspects

# -----------------------------------------
# MAIN DAILY TRANSIT FUNCTION
# -----------------------------------------

def get_today_transits(kundali: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes all transits for TODAY based on birth chart.
    """

    if swe is None:
        raise RuntimeError("PySwisseph not installed")

    # Setup
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    today = datetime.date.today()
    jd = swe.julday(today.year, today.month, today.day, 0.0)

    # Required natal references
    moon_rashi = kundali["rashi"]["english"]
    lagna_rashi = kundali["lagna"]["english"]

    out: Dict[str, Any] = {}

    # -------------------------------------
    # For each planet — compute today's gochar
    # -------------------------------------
    for planet in PLANET_IDS.keys():
        lon, speed = _sidereal_longitude_speed(jd, planet)
        sign = _sign_from_longitude(lon)
        
        nak_idx, pada, nak_name = _calculate_nakshatra(lon)
        
        is_retro = speed < 0
        if planet in ["rahu", "ketu"]:
            is_retro = True # Nodes are always retro (mostly)

        out[planet] = {
            "longitude": round(lon, 2),
            "sign": sign,
            "house_from_moon": _house_offset(moon_rashi, sign),
            "house_from_lagna": _house_offset(lagna_rashi, sign),
            "nakshatra": nak_name,
            "nakshatra_id": nak_idx,
            "pada": pada,
            "is_retrograde": is_retro,
            "aspects": _get_aspects(planet, sign)
        }

    return {
        "date": today.isoformat(),
        "transits": out
    }

def get_daily_transit(kundali: Dict[str, Any]) -> Dict[str, Any]:
    """Backwards-compatible alias used by older orchestrators."""
    return get_today_transits(kundali)
