"""Simplified Ashtakavarga (SAV/BAV) evaluation."""

from __future__ import annotations

from typing import Any, Dict

BENEFIC_PLANETS = {"jupiter", "venus", "moon", "mercury"}
MALEFIC_PLANETS = {"sun", "mars", "saturn", "rahu", "ketu"}

PLANET_ASPECTS = {
    "sun": {7},
    "moon": {7},
    "mercury": {7},
    "venus": {7},
    "mars": {4, 7, 8},
    "jupiter": {5, 7, 9},
    "saturn": {3, 7, 10},
    "rahu": {5, 7, 9},
    "ketu": {5, 7, 9},
}

MAX_SCORE = 10


def _house_distance(source: int, target: int) -> int:
    return (target - source) % 12 or 12


def _bindu_score(chart: Dict[str, Any], target_house: int) -> float:
    score = 0.0
    for planet, pdata in chart.get("planets", {}).items():
        try:
            planet_house = int(pdata.get("house", 0))
        except (TypeError, ValueError):
            continue
        if planet_house == 0:
            continue
        if planet_house == target_house:
            score += 1.0 if planet in BENEFIC_PLANETS else 0.5
            continue
        diff = _house_distance(planet_house, target_house)
        aspects = PLANET_ASPECTS.get(planet, set())
        if diff in aspects:
            score += 1.0 if planet in BENEFIC_PLANETS else 0.5
    return min(8.0, round(score, 2))


def _chart_bindus(chart: Dict[str, Any]) -> Dict[str, float]:
    seventh_bav = _bindu_score(chart, 7)
    venus_house = int(chart["planets"]["venus"]["house"]) if "venus" in chart.get("planets", {}) else 0
    jupiter_house = int(chart["planets"]["jupiter"]["house"]) if "jupiter" in chart.get("planets", {}) else 0

    venus_bav = _bindu_score(chart, venus_house or 1)
    jupiter_bav = _bindu_score(chart, jupiter_house or 1)

    sav_total = seventh_bav + venus_bav + jupiter_bav + 8  # baseline for remaining houses

    return {
        "seventh_bav": round(seventh_bav, 2),
        "venus_bav": round(venus_bav, 2),
        "jupiter_bav": round(jupiter_bav, 2),
        "sav": round(sav_total, 2),
    }


def _classify_sav(sav_score: float) -> str:
    if sav_score >= 28:
        return "strong"
    if sav_score >= 22:
        return "medium"
    return "weak"


def evaluate_ashtakavarga(boy_chart: Dict[str, Any], girl_chart: Dict[str, Any]) -> Dict[str, Any]:
    boy_bindus = _chart_bindus(boy_chart)
    girl_bindus = _chart_bindus(girl_chart)

    average_sav = (boy_bindus["sav"] + girl_bindus["sav"]) / 2

    if average_sav >= 28:
        combined_score = 10
    elif average_sav >= 25:
        combined_score = 8
    elif average_sav >= 22:
        combined_score = 6
    elif average_sav >= 18:
        combined_score = 4
    else:
        combined_score = 2

    return {
        "score": combined_score,
        "max_score": MAX_SCORE,
        "details": {
            "boy": {**boy_bindus, "classification": _classify_sav(boy_bindus["sav"])},
            "girl": {**girl_bindus, "classification": _classify_sav(girl_bindus["sav"])},
            "average_sav": round(average_sav, 2),
        },
    }
