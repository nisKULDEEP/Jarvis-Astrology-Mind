import pytest
from astro.prediction.rules_engine import generate_daily_rules

def test_rules_engine_basic():
    # Mock Inputs
    kundali = {
        "rashi": {"english": "Aries"},
        "lagna": {"english": "Cancer"},
        "dosha": {"mangal_dosha": {"present": False}},
        "yogas": {}
    }
    
    panchang = {
        "tithi": {"name": "Ekadashi"},
        "nakshatra": {"name": "Pushya"},
        "yoga": {"name": "Siddhi"},
        "karana": {"name": "Bava"},
        "rahu_kaal": {"start": "09:00", "end": "10:30"},
        "yamaganda": {"start": "06:00", "end": "07:30"},
        "abhijit_muhurta": {"start": "12:00", "end": "12:48"}
    }
    
    transit = {
        "transits": {
            "moon": {"house_from_moon": 1, "is_retrograde": False},
            "sun": {"house_from_lagna": 10, "is_retrograde": False},
            "mars": {"house_from_lagna": 3, "is_retrograde": False},
            "jupiter": {"house_from_moon": 5, "is_retrograde": False},
            "saturn": {"house_from_moon": 3, "is_retrograde": False},
            "mercury": {"house_from_lagna": 2, "is_retrograde": True}, # Retrograde!
            "venus": {"house_from_lagna": 5, "is_retrograde": False},
            "rahu": {"house_from_lagna": 11, "is_retrograde": True},
            "ketu": {"house_from_lagna": 5, "is_retrograde": True}
        }
    }
    
    rules = generate_daily_rules(kundali, panchang, transit)
    
    # Check Tithi Rules (Ekadashi -> Spiritual)
    assert "today_do" in rules
    assert any("spiritual" in x.lower() for x in rules["today_do"])
    
    # Check Nakshatra Rules (Pushya -> Auspicious)
    assert "mood" in rules
    assert any("auspicious" in x.lower() for x in rules["mood"])
    
    # Check Transit Rules (Sun in 10th -> Career)
    assert "career" in rules
    assert any("Leadership" in x for x in rules["career"])
    
    # Check Retrograde Rule (Mercury Retro -> Avoid contracts)
    assert "today_avoid" in rules
    assert any("Mercury Retro" in x for x in rules["today_avoid"])
    
    # Check Abhijit
    assert any("Abhijit" in x for x in rules["today_do"])

if __name__ == "__main__":
    test_rules_engine_basic()
