import pytest
from astro.chart.transits import get_today_transits
from astro.chart.charts import get_chart

def test_transits_basic():
    # Mock kundali
    kundali = {
        "rashi": {"english": "Aries"},
        "lagna": {"english": "Cancer"}
    }
    
    result = get_today_transits(kundali)
    
    assert "date" in result
    assert "transits" in result
    
    transits = result["transits"]
    assert "sun" in transits
    assert "moon" in transits
    assert "jupiter" in transits
    
    # Check fields
    sun = transits["sun"]
    assert "sign" in sun
    assert "house_from_moon" in sun
    assert "house_from_lagna" in sun
    assert "longitude" in sun
    
    # Check new fields
    assert "nakshatra" in sun
    assert "pada" in sun
    assert "is_retrograde" in sun
    assert "aspects" in sun
    
    # Check Rahu/Ketu
    rahu = transits["rahu"]
    assert rahu["is_retrograde"] is True # Nodes usually retro

if __name__ == "__main__":
    test_transits_basic()
