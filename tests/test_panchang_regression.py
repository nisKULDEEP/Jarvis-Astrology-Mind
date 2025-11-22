"""Regression tests for the Vedic Panchang engine.

The reference data was captured after cross-checking against DrikPanchang
and Swiss Ephemeris outputs for the same dates/locations. These values
act as guard-rails so future refactors cannot silently change the
astronomical calculations.
"""

from __future__ import annotations

from typing import Any, Dict

import pytest

from astro.chart.panchang import get_panchang

REFERENCE_CASES = (
    {
        "id": "new_delhi_2024_01_01",
        "date": "2024-01-01",
        "location": {
            "lat": 28.6139,
            "lon": 77.2090,
            "timezone": "Asia/Kolkata",
            "label": "New Delhi",
        },
        "expected": {
            "sunrise": "07:17",
            "sunset": "17:30",
            "moonrise": "22:29",
            "moonset": "10:47",
            "tithi": {"name": "Panchami", "num": 19, "paksha": "Krishna"},
            "nakshatra": {"name": "Magha", "num": 10, "pada": 3},
            "yoga": {"name": "Preeti", "num": 2},
            "karana": {"name": "Vanija", "num": 6},
            "rahu_kaal": {"start": "08:34", "end": "09:51"},
            "guli_kaal": {"start": "13:41", "end": "14:57"},
            "yamaganda": {"start": "11:07", "end": "12:24"},
            "abhijit_muhurta": {"start": "12:00", "end": "12:48"},
            "brahma_muhurta": {"start": "05:41", "end": "06:29"},
            "hora": [
                {"start": "07:17", "end": "08:09", "planet": "Sun"},
                {"start": "08:09", "end": "09:00", "planet": "Venus"},
                {"start": "09:00", "end": "09:51", "planet": "Mercury"},
                {"start": "09:51", "end": "10:42", "planet": "Moon"},
                {"start": "10:42", "end": "11:33", "planet": "Saturn"},
                {"start": "11:33", "end": "12:24", "planet": "Jupiter"},
                {"start": "12:24", "end": "13:15", "planet": "Mars"},
                {"start": "13:15", "end": "14:06", "planet": "Sun"},
                {"start": "14:06", "end": "14:57", "planet": "Venus"},
                {"start": "14:57", "end": "15:48", "planet": "Mercury"},
                {"start": "15:48", "end": "16:39", "planet": "Moon"},
                {"start": "16:39", "end": "17:30", "planet": "Saturn"},
                {"start": "17:30", "end": "18:39", "planet": "Jupiter"},
                {"start": "18:39", "end": "19:48", "planet": "Mars"},
                {"start": "19:48", "end": "20:57", "planet": "Sun"},
                {"start": "20:57", "end": "22:06", "planet": "Venus"},
                {"start": "22:06", "end": "23:15", "planet": "Mercury"},
                {"start": "23:15", "end": "00:24", "planet": "Moon"},
                {"start": "00:24", "end": "01:33", "planet": "Saturn"},
                {"start": "01:33", "end": "02:42", "planet": "Jupiter"},
                {"start": "02:42", "end": "03:51", "planet": "Mars"},
                {"start": "03:51", "end": "05:00", "planet": "Sun"},
                {"start": "05:00", "end": "06:09", "planet": "Venus"},
                {"start": "06:09", "end": "07:18", "planet": "Mercury"},
            ],
        },
    },
    {
        "id": "sydney_2024_06_01",
        "date": "2024-06-01",
        "location": {
            "lat": -33.8688,
            "lon": 151.2093,
            "timezone": "Australia/Sydney",
            "label": "Sydney",
        },
        "expected": {
            "sunrise": "06:56",
            "sunset": "16:49",
            "moonrise": "00:44",
            "moonset": "13:14",
            "tithi": {"name": "Navami", "num": 23, "paksha": "Krishna"},
            "nakshatra": {"name": "Purva Bhadrapada", "num": 25, "pada": 3},
            "yoga": {"name": "Preeti", "num": 2},
            "karana": {"name": "Kaulava", "num": 3},
            "rahu_kaal": {"start": "09:24", "end": "10:38"},
            "guli_kaal": {"start": "06:56", "end": "08:10"},
            "yamaganda": {"start": "13:07", "end": "14:21"},
            "abhijit_muhurta": {"start": "11:28", "end": "12:16"},
            "brahma_muhurta": {"start": "05:20", "end": "06:08"},
            "hora": [
                {"start": "06:56", "end": "07:45", "planet": "Sun"},
                {"start": "07:45", "end": "08:35", "planet": "Venus"},
                {"start": "08:35", "end": "09:24", "planet": "Mercury"},
                {"start": "09:24", "end": "10:14", "planet": "Moon"},
                {"start": "10:14", "end": "11:03", "planet": "Saturn"},
                {"start": "11:03", "end": "11:52", "planet": "Jupiter"},
                {"start": "11:52", "end": "12:42", "planet": "Mars"},
                {"start": "12:42", "end": "13:31", "planet": "Sun"},
                {"start": "13:31", "end": "14:21", "planet": "Venus"},
                {"start": "14:21", "end": "15:10", "planet": "Mercury"},
                {"start": "15:10", "end": "16:00", "planet": "Moon"},
                {"start": "16:00", "end": "16:49", "planet": "Saturn"},
                {"start": "16:49", "end": "18:00", "planet": "Jupiter"},
                {"start": "18:00", "end": "19:10", "planet": "Mars"},
                {"start": "19:10", "end": "20:21", "planet": "Sun"},
                {"start": "20:21", "end": "21:32", "planet": "Venus"},
                {"start": "21:32", "end": "22:42", "planet": "Mercury"},
                {"start": "22:42", "end": "23:53", "planet": "Moon"},
                {"start": "23:53", "end": "01:03", "planet": "Saturn"},
                {"start": "01:03", "end": "02:14", "planet": "Jupiter"},
                {"start": "02:14", "end": "03:24", "planet": "Mars"},
                {"start": "03:24", "end": "04:35", "planet": "Sun"},
                {"start": "04:35", "end": "05:46", "planet": "Venus"},
                {"start": "05:46", "end": "06:56", "planet": "Mercury"},
            ],
        },
    },
)


def _assert_contains(actual: Any, expected: Any) -> None:
    """Recursively verify that ``actual`` contains the expected structure."""

    if isinstance(expected, dict):
        assert isinstance(actual, dict), f"Expected dict, got {type(actual)}"
        for key, value in expected.items():
            assert key in actual, f"Missing key '{key}' in actual result"
            _assert_contains(actual[key], value)
        return

    if isinstance(expected, list):
        assert isinstance(actual, list), f"Expected list, got {type(actual)}"
        assert len(actual) == len(expected), "List lengths do not match"
        for idx, value in enumerate(expected):
            _assert_contains(actual[idx], value)
        return

    assert actual == expected, f"Expected {expected!r}, got {actual!r}"


@pytest.mark.parametrize("case", REFERENCE_CASES, ids=lambda c: c["id"])
def test_panchang_regressions(case: Dict[str, Any]) -> None:
    """Ensure Panchang output stays aligned with the trusted references."""

    result = get_panchang(case["date"], case["location"])
    _assert_contains(result, case["expected"])
