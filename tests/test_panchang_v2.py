import pytest
from astro.panchang.panchang import get_panchang
from datetime import datetime

def test_panchang_basic():
    # Test for New Delhi on a specific date
    date = "2025-11-21"
    location = {"lat": 28.6139, "lon": 77.2090} # Use coords to bypass geopy
    
    result = get_panchang(date, location)
    
    assert result["date"] == date
    assert "sunrise" in result
    assert "sunset" in result
    assert "tithi" in result
    assert "tithi_nature" in result
    assert "nakshatra" in result
    assert "nakshatra_nature" in result
    assert "yoga" in result
    assert "karana" in result
    assert "rahu_kaal" in result
    assert "brahma_muhurta" in result
    assert "hora" in result
    assert "weekday" in result
    
    # Check Hora count
    assert len(result["hora"]) == 24
    
    # Check Hora logic (approximate)
    # 2025-11-21 is a Friday. First Hora should be Venus.
    if result["weekday"] == "Friday":
        assert result["hora"][0]["planet"] == "Venus"

def test_panchang_accuracy():
    # Known values for 2023-01-01 New Delhi (approximate check)
    # Sunrise: ~7:14, Sunset: ~17:35
    date = "2023-01-01"
    location = {"lat": 28.6139, "lon": 77.2090}
    
    result = get_panchang(date, location)
    
    sr = result["sunrise"]
    ss = result["sunset"]
    
    assert sr.startswith("07:")
    assert ss.startswith("17:")

if __name__ == "__main__":
    test_panchang_basic()
    test_panchang_accuracy()
    print("All tests passed!")
