"""Navamsa (D9) chart utilities.

Provides helpers to derive Navamsa placement for lagna and planets
from the base birth chart (D1). The Navamsa chart is represented using
whole-sign houses for ease of downstream compatibility logic.
"""

from __future__ import annotations

from typing import Any, Dict

from astro.core.maps import SIGN_MAP

SIGN_ORDER = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

SIGN_NATURE = {
    "Aries": "movable",
    "Taurus": "fixed",
    "Gemini": "dual",
    "Cancer": "movable",
    "Leo": "fixed",
    "Virgo": "dual",
    "Libra": "movable",
    "Scorpio": "fixed",
    "Sagittarius": "dual",
    "Capricorn": "movable",
    "Aquarius": "fixed",
    "Pisces": "dual",
}

NATURE_OFFSETS = {
    "movable": 0,
    "fixed": 8,  # 9th sign from the base
    "dual": 4,   # 5th sign from the base
}

NAVAMSA_SEGMENT = 30 / 9  # 3°20′ per Navamsa


def _sign_index(sign: str) -> int:
    try:
        return SIGN_ORDER.index(sign)
    except ValueError as exc:
        raise ValueError(f"Unsupported sign name for Navamsa: {sign}") from exc


def compute_navamsa_sign(sign: str, degree_within_sign: float) -> str:
    """Return the Navamsa sign for a planet/lagna given its rashi sign & degree."""
    nature = SIGN_NATURE.get(sign)
    if nature is None:
        raise ValueError(f"Cannot determine sign nature for {sign}")

    start_index = (_sign_index(sign) + NATURE_OFFSETS[nature]) % 12
    segment_index = int(degree_within_sign // NAVAMSA_SEGMENT)
    nav_index = (start_index + segment_index) % 12
    return SIGN_ORDER[nav_index]


def _house_from_sign(sign: str, lagna_sign: str) -> int:
    lag_idx = _sign_index(lagna_sign)
    sign_idx = _sign_index(sign)
    return ((sign_idx - lag_idx) % 12) + 1


def build_navamsa_chart(chart_data: Dict[str, Any]) -> Dict[str, Any]:
    """Construct a Navamsa chart (lagna, houses, planets) from D1 chart data."""
    lagna_info = chart_data.get("lagna", {})
    lagna_sign = lagna_info.get("english")
    lagna_degree = lagna_info.get("degree")
    if lagna_degree is None:
        # Older stored charts may only have absolute longitude recorded
        longitude = lagna_info.get("longitude")
        if longitude is not None:
            lagna_degree = float(longitude) % 30
    if lagna_degree is None:
        # As a last resort assume mid-sign to avoid crashing analytics
        lagna_degree = 15.0

    if lagna_sign is None or lagna_degree is None:
        raise ValueError("Chart data missing lagna sign/degree for Navamsa computation")

    nav_lagna_sign = compute_navamsa_sign(lagna_sign, lagna_degree)

    # Build houses using whole-sign mapping starting from Navamsa lagna
    houses = {}
    for idx in range(12):
        sign = SIGN_ORDER[(SIGN_ORDER.index(nav_lagna_sign) + idx) % 12]
        houses[str(idx + 1)] = {
            "english": sign,
            "hindi": SIGN_MAP.get(sign, sign),
        }

    planets = {}
    for name, pdata in chart_data.get("planets", {}).items():
        d1_sign = pdata["sign"]["english"]
        degree = pdata.get("degree", 0.0)
        nav_sign = compute_navamsa_sign(d1_sign, degree)
        planets[name] = {
            "sign": {
                "english": nav_sign,
                "hindi": SIGN_MAP.get(nav_sign, nav_sign),
            },
            "house": _house_from_sign(nav_sign, nav_lagna_sign),
        }

    return {
        "lagna": {
            "english": nav_lagna_sign,
            "hindi": SIGN_MAP.get(nav_lagna_sign, nav_lagna_sign),
        },
        "houses": houses,
        "planets": planets,
    }


def is_navamsa_mars_manglik(navamsa_chart: Dict[str, Any]) -> bool:
    """Check whether Mars occupies Manglik-sensitive houses in Navamsa."""
    mangal_houses = {1, 2, 4, 7, 8, 12}
    mars = navamsa_chart.get("planets", {}).get("mars")
    if not mars:
        return False
    return int(mars.get("house", 0)) in mangal_houses
