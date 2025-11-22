"""Navamsa compatibility scoring."""

from __future__ import annotations

from typing import Any, Dict, List

from astro.chart.navamsa import build_navamsa_chart, is_navamsa_mars_manglik

SIGN_ORDER = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]

ELEMENT_MAP = {
    "Aries": "Fire",
    "Leo": "Fire",
    "Sagittarius": "Fire",
    "Taurus": "Earth",
    "Virgo": "Earth",
    "Capricorn": "Earth",
    "Gemini": "Air",
    "Libra": "Air",
    "Aquarius": "Air",
    "Cancer": "Water",
    "Scorpio": "Water",
    "Pisces": "Water",
}

PLANET_OWNERSHIP = {
    "Sun": {"Leo"},
    "Moon": {"Cancer"},
    "Mars": {"Aries", "Scorpio"},
    "Mercury": {"Gemini", "Virgo"},
    "Jupiter": {"Sagittarius", "Pisces"},
    "Venus": {"Taurus", "Libra"},
    "Saturn": {"Capricorn", "Aquarius"},
}

PLANET_EXALTATION = {
    "Sun": "Aries",
    "Moon": "Taurus",
    "Mars": "Capricorn",
    "Mercury": "Virgo",
    "Jupiter": "Cancer",
    "Venus": "Pisces",
    "Saturn": "Libra",
}

PLANET_DEBILITATION = {
    "Sun": "Libra",
    "Moon": "Scorpio",
    "Mars": "Cancer",
    "Mercury": "Pisces",
    "Jupiter": "Capricorn",
    "Venus": "Virgo",
    "Saturn": "Aries",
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
    "Sun": {"Saturn", "Venus"},
    "Moon": {"Mars", "Saturn"},
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Venus", "Mercury"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon"},
}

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

MANGAL_HOUSES = {1, 2, 4, 7, 8, 12}

MAX_SCORE = 20


def _sign_distance(sign_a: str, sign_b: str) -> int:
    idx_a = SIGN_ORDER.index(sign_a)
    idx_b = SIGN_ORDER.index(sign_b)
    return (idx_b - idx_a) % 12


def _compat_score(sign_a: str, sign_b: str, max_points: int) -> int:
    if sign_a == sign_b:
        return max_points
    dist = _sign_distance(sign_a, sign_b)
    if dist in {4, 8}:  # trine relationship
        return max_points - 1
    if dist in {3, 9}:  # sextile-like support
        return max_points - 2
    if dist == 6:
        return max_points - 3
    if ELEMENT_MAP.get(sign_a) == ELEMENT_MAP.get(sign_b):
        return max_points - 2
    return max_points - 4


def _planet_strength(navamsa_chart: Dict[str, Any], planet: str) -> float:
    pdata = navamsa_chart.get("planets", {}).get(planet.lower())
    if not pdata:
        return 0.0
    sign = pdata["sign"]["english"]
    strength = 0.5  # baseline neutral

    if sign in PLANET_OWNERSHIP.get(planet, set()):
        strength = 1.0
    elif sign == PLANET_EXALTATION.get(planet):
        strength = 1.0
    elif sign == PLANET_DEBILITATION.get(planet):
        strength = 0.0

    elif planet in PLANET_FRIENDS:
        lord = SIGN_LORDS[sign]
        if lord in PLANET_FRIENDS[planet]:
            strength = 0.75
        elif lord in PLANET_ENEMIES.get(planet, set()):
            strength = 0.25

    house = int(pdata.get("house", 0))
    if house in {6, 8, 12}:
        strength -= 0.15
    return max(0.0, min(1.0, strength))


def _seven_lord_strength(d1_chart: Dict[str, Any], nav_chart: Dict[str, Any]) -> float:
    seventh_sign = d1_chart.get("houses", {}).get("7", {}).get("english")
    if not seventh_sign:
        return 0.0
    lord = SIGN_LORDS.get(seventh_sign)
    if not lord:
        return 0.0
    return _planet_strength(nav_chart, lord)


def _mars_correction(nav_chart: Dict[str, Any]) -> Dict[str, Any]:
    mars_data = nav_chart.get("planets", {}).get("mars")
    if not mars_data:
        return {"navamsa_manglik": False, "house": None}
    house = int(mars_data.get("house", 0))
    return {
        "navamsa_manglik": house in MANGAL_HOUSES,
        "house": house,
    }


def evaluate_navamsa_compatibility(boy_chart: Dict[str, Any], girl_chart: Dict[str, Any]) -> Dict[str, Any]:
    """Compute Navamsa-derived compatibility score (0-20)."""
    boy_nav = build_navamsa_chart(boy_chart)
    girl_nav = build_navamsa_chart(girl_chart)

    lagna_score = _compat_score(
        boy_nav["lagna"]["english"], girl_nav["lagna"]["english"], 5
    )
    moon_score = _compat_score(
        boy_nav["planets"]["moon"]["sign"]["english"],
        girl_nav["planets"]["moon"]["sign"]["english"],
        4,
    )

    seventh_strength = (
        _seven_lord_strength(boy_chart, boy_nav) +
        _seven_lord_strength(girl_chart, girl_nav)
    ) / 2
    seventh_score = int(round(seventh_strength * 4))

    venus_score = int(round((
        _planet_strength(boy_nav, "Venus") + _planet_strength(girl_nav, "Venus")
    ) / 2 * 3))

    jupiter_score = int(round((
        _planet_strength(boy_nav, "Jupiter") + _planet_strength(girl_nav, "Jupiter")
    ) / 2 * 2))

    mars_corr_boy = _mars_correction(boy_nav)
    mars_corr_girl = _mars_correction(girl_nav)
    manglik_mismatch = mars_corr_boy["navamsa_manglik"] ^ mars_corr_girl["navamsa_manglik"]
    mars_score = 2 if not manglik_mismatch else 0

    total_score = lagna_score + moon_score + seventh_score + venus_score + jupiter_score + mars_score
    total_score = max(0, min(MAX_SCORE, total_score))

    return {
        "score": total_score,
        "max_score": MAX_SCORE,
        "components": {
            "lagna": lagna_score,
            "moon": moon_score,
            "seventh_lord": seventh_score,
            "venus": venus_score,
            "jupiter": jupiter_score,
            "mars_correction": mars_score,
        },
        "details": {
            "boy_navamsa": boy_nav,
            "girl_navamsa": girl_nav,
            "navamsa_manglik": {
                "boy": mars_corr_boy,
                "girl": mars_corr_girl,
            },
        },
    }
