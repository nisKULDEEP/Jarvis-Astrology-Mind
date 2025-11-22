# astro/prediction/rules_engine.py

"""
DAILY PREDICTION RULE ENGINE (UPDATED FOR NEW TRANSIT ENGINE)
-------------------------------------------------------------

This module now uses:
    → transit_engine.get_today_transits()
    → full 9-planet transit map
    → expanded rule set for Mercury, Venus, Rahu, Ketu

Outputs deterministic rule hits.
"""

from typing import Dict, Any, List
from astro.prediction.daily_logic import (
    TITHI_GOOD, TITHI_AVOID, NAK_POSITIVE, NAK_NEGATIVE,
    YOGA_GOOD, YOGA_BAD
)

# ---------------------------------------------------------
# Helper: Add rule
# ---------------------------------------------------------

def _add(out: Dict[str, List[str]], key: str, text: str):
    if text:
        out.setdefault(key, []).append(text)


# ---------------------------------------------------------
# TITHI RULES
# ---------------------------------------------------------

def apply_tithi_rules(tithi, out):
    name = tithi["name"]
    for x in TITHI_GOOD.get(name, []):
        _add(out, "today_do", x)
    for x in TITHI_AVOID.get(name, []):
        _add(out, "today_avoid", x)


# ---------------------------------------------------------
# NAKSHATRA RULES
# ---------------------------------------------------------

def apply_nakshatra_rules(nak, out):
    name = nak["name"]
    if name in NAK_POSITIVE:
        _add(out, "mood", NAK_POSITIVE[name])
    if name in NAK_NEGATIVE:
        _add(out, "mood", NAK_NEGATIVE[name])


# ---------------------------------------------------------
# YOGA & KARANA RULES
# ---------------------------------------------------------

def apply_yoga_rules(yoga, out):
    name = yoga["name"]
    if name in YOGA_GOOD:
        _add(out, "today_do", YOGA_GOOD[name])
    if name in YOGA_BAD:
        _add(out, "today_avoid", YOGA_BAD[name])


def apply_karana_rules(karana, out):
    name = karana["name"]
    if name == "Vishti":
        _add(out, "today_avoid", "Avoid travel & deals during Vishti Karana")
    else:
        _add(out, "today_do", "Good for routine work")


# ---------------------------------------------------------
# TRANSIT RULES (EXPANDED FOR 9 PLANETS)
# ---------------------------------------------------------

def apply_transit_rules(transit: Dict[str, Any], kundali: Dict[str, Any], out):

    tx = transit["transits"]

    # MOON → Mood
    moon = tx["moon"]
    if moon["house_from_moon"] in (1, 2, 5, 7, 9, 11):
        _add(out, "mood", "Positive emotional balance")
    else:
        _add(out, "mood", "Mood fluctuations possible")

    # SUN → Career & vitality
    sun = tx["sun"]
    if sun["house_from_lagna"] in (10, 11):
        _add(out, "career", "Leadership & recognition today")
    if sun["house_from_lagna"] == 2:
        _add(out, "career", "Control speech in meetings")

    # MARS → aggression / health
    mars = tx["mars"]
    if mars["house_from_lagna"] in (1, 7):
        _add(out, "relationships", "Avoid aggression or impulsive talk")
    if mars["house_from_lagna"] in (6, 12):
        _add(out, "health", "Take care of fatigue & inflammation")
    if mars.get("is_retrograde"):
        _add(out, "today_avoid", "Avoid starting conflicts or lawsuits (Mars Retro)")

    # JUPITER → fortune / finance
    jup = tx["jupiter"]
    if jup["house_from_moon"] in (2, 5, 9, 11):
        _add(out, "finance", "Good for money matters, gains")
    else:
        _add(out, "finance", "Avoid unnecessary spending")
    if jup.get("is_retrograde"):
        _add(out, "finance", "Review financial plans, delay big investments")

    # SATURN → career, discipline, health
    sat = tx["saturn"]
    if sat["house_from_moon"] in (3, 6, 10, 11):
        _add(out, "career", "Hard work brings success")
    if sat["house_from_moon"] in (12, 1, 2):
        _add(out, "health", "Sade-Sati influence: Stay calm")
    if sat.get("is_retrograde"):
        _add(out, "career", "Delays in work expected, be patient")

    # MERCURY → communication, business
    merc = tx["mercury"]
    if merc["house_from_lagna"] in (2, 3, 6, 10):
        _add(out, "career", "Good for communication, emails, negotiation")
    else:
        _add(out, "career", "Think twice before sending important messages")
    if merc.get("is_retrograde"):
        _add(out, "today_avoid", "Avoid signing new contracts (Mercury Retro)")

    # VENUS → love, comfort, beauty
    ven = tx["venus"]
    if ven["house_from_lagna"] in (1, 5, 7, 11):
        _add(out, "relationships", "Romantic harmony improves")
    else:
        _add(out, "relationships", "Be patient in love matters")
    if ven.get("is_retrograde"):
        _add(out, "relationships", "Re-evaluate relationships, avoid new commitments")

    # RAHU → confusion, ambition
    rahu = tx["rahu"]
    if rahu["house_from_lagna"] in (1, 10, 11):
        _add(out, "career", "Strong ambition today — use wisely")
    if rahu["house_from_lagna"] in (6, 8, 12):
        _add(out, "mood", "Avoid overthinking or confusing choices")

    # KETU → spirituality, detachment
    ketu = tx["ketu"]
    if ketu["house_from_lagna"] in (1, 9, 12):
        _add(out, "spiritual", "Good day for meditation")
    if ketu["house_from_lagna"] in (7,):
        _add(out, "relationships", "Avoid unnecessary distance")


# ---------------------------------------------------------
# KUNDALI DOSHA / YOGA RULES
# ---------------------------------------------------------

def apply_kundali_rules(kundali, out):
    dosha = kundali.get("dosha", {})
    yogas = kundali.get("yogas", {})

    if dosha.get("mangal_dosha", {}).get("present"):
        _add(out, "relationships", "Be mindful of frustration today")

    if yogas.get("gaja_kesari", {}).get("present"):
        _add(out, "mood", "Strong blessings today")

    if yogas.get("vipreet_raj_yoga", {}).get("present"):
        _add(out, "career", "Unexpected gains possible")


# ---------------------------------------------------------
# PANCHANG KALA RULES
# ---------------------------------------------------------

def apply_kala_rules(panchang, out):
    rahu = panchang.get("rahu_kaal")
    if rahu:
        _add(out, "today_avoid", f"Rahukaal: Avoid important tasks ({rahu['start']}–{rahu['end']})")

    yama = panchang.get("yamaganda")
    if yama:
        _add(out, "today_avoid", f"Yamaganda: Avoid travel ({yama['start']}–{yama['end']})")
        
    abhijit = panchang.get("abhijit_muhurta")
    if abhijit:
        _add(out, "today_do", f"Abhijit Muhurta: Best time for success ({abhijit['start']}–{abhijit['end']})")


# ---------------------------------------------------------
# REMEDIES
# ---------------------------------------------------------

def apply_daily_remedies(out):
    remedies = []

    if "Mood fluctuations" in "".join(out.get("mood", [])):
        remedies.append("Offer water + milk to Moon after sunset")

    if "health" in out:
        remedies.append("Do light pranayama for 10 minutes")

    if "relationships" in out:
        remedies.append("Avoid confrontation; chant 'Om Shanti' 11 times")

    out["remedies"] = remedies


# ---------------------------------------------------------
# MAIN ORCHESTRATOR
# ---------------------------------------------------------

def generate_daily_rules(kundali, panchang, transit, dasha=None):

    out = {}

    apply_tithi_rules(panchang["tithi"], out)
    apply_nakshatra_rules(panchang["nakshatra"], out)
    apply_yoga_rules(panchang["yoga"], out)
    apply_karana_rules(panchang["karana"], out)
    apply_kala_rules(panchang, out)

    apply_transit_rules(transit, kundali, out)

    apply_kundali_rules(kundali, out)

    apply_daily_remedies(out)

    return out
