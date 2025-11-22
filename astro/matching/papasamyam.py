"""Papasamyam (malefic balance) evaluation."""

from __future__ import annotations

from typing import Any, Dict

MALEFIC_PLANETS = ["sun", "mars", "saturn", "rahu", "ketu"]
HOUSE_WEIGHTS = {
    1: 1.5,
    2: 1.0,
    4: 1.2,
    5: 0.8,
    7: 1.5,
    8: 2.0,
    12: 1.2,
}

MAX_SCORE = 2


def _malefic_score(chart: Dict[str, Any]) -> float:
    score = 0.0
    planets = chart.get("planets", {})
    for planet in MALEFIC_PLANETS:
        pdata = planets.get(planet)
        if not pdata:
            continue
        try:
            house = int(pdata.get("house", 0))
        except (TypeError, ValueError):
            continue
        if house == 0:
            continue
        weight = HOUSE_WEIGHTS.get(house, 0.7)
        score += weight
    return round(score, 2)


def evaluate_papasamyam(boy_chart: Dict[str, Any], girl_chart: Dict[str, Any]) -> Dict[str, Any]:
    boy_score = _malefic_score(boy_chart)
    girl_score = _malefic_score(girl_chart)

    difference = abs(boy_score - girl_score)

    if difference <= 1:
        comp_score = 2
        severity = "balanced"
    elif difference <= 2:
        comp_score = 1
        severity = "caution"
    else:
        comp_score = 0
        severity = "imbalance"

    return {
        "score": comp_score,
        "max_score": MAX_SCORE,
        "details": {
            "boy_malefic": boy_score,
            "girl_malefic": girl_score,
            "difference": difference,
            "severity": severity,
        }
    }
