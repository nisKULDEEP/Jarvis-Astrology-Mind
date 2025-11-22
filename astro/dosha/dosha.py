# astro/dosha.py
"""
Dosha detection utilities.
Provides:
 - compute_doshas(payload) -> dict
   where payload is expected to include:
     - planets: dict (planet -> { "house": int, "sign": {"english": "..."} })
     - nakshatra: { "english": "Ashwini" }
Return shape:
{
  "mangal_dosha": {"present": bool, "house": int, "severity": "low|medium|high"},
  "nadi_dosha": {"nadi": {"english": "Adi", "hindi": "आदि"}},
  "kaal_sarp_dosha": {"present": bool, "enclosed_signs": [...], "notes": "..."},
  "pitra_dosha": {"present": bool}
}
"""

from typing import Dict, Any, List

# Nadi mapping (classical grouping)
NADI_MAP = {
    # Adi (आदि), Madhya (मध्य), Antya (अन्त्य)
    "Ashwini": "Adi", "Bharani": "Adi", "Krittika": "Madhya",
    "Rohini": "Madhya", "Mrigashirsha": "Madhya", "Ardra": "Antya",
    "Punarvasu": "Adi", "Pushya": "Madhya", "Ashlesha": "Antya",
    "Magha": "Adi", "Purva Phalguni": "Adi", "Uttara Phalguni": "Madhya",
    "Hasta": "Adi", "Chitra": "Madhya", "Swati": "Antya",
    "Vishakha": "Madhya", "Anuradha": "Adi", "Jyeshtha": "Antya",
    "Moola": "Antya", "Purva Ashadha": "Madhya", "Uttara Ashadha": "Adi",
    "Shravana": "Madhya", "Dhanishta": "Adi", "Shatabhisha": "Antya",
    "Purva Bhadrapada": "Madhya", "Uttara Bhadrapada": "Antya", "Revati": "Adi"
}

NADI_HINDI = {
    "Adi": "आदि",
    "Madhya": "मध्य",
    "Antya": "अन्त्य"
}

# Common Manglik houses — many sources use [1,2,4,7,8,12].
# This is configurable — change if you prefer a different rule.
DEFAULT_MANGAL_HOUSES = [1, 2, 4, 7, 8, 12]

# Helper to normalize sign/house input
def _safe_get_planet_house(planets: Dict[str, Any], pname: str) -> int:
    try:
        return int(planets[pname]["house"])
    except Exception:
        return -1

def detect_mangal(planets: Dict[str, Any], mangal_houses: List[int] = DEFAULT_MANGAL_HOUSES):
    """
    Determine Manglik (Mangal Dosha) presence.
    Common rule: If Mars is placed in certain houses -> Manglik.
    Returns dict: { present: bool, house: int, severity: "low|medium|high" }
    """
    house = _safe_get_planet_house(planets, "mars")
    present = house in mangal_houses
    # severity heuristic: if Mars in 1 or 8 -> higher severity; else medium/low
    severity = "none"
    if present:
        if house in [1, 8]:
            severity = "high"
        elif house in [2, 4, 7]:
            severity = "medium"
        else:
            severity = "low"
    else:
        severity = "none"

    return {"present": present, "house": house if house > 0 else None, "severity": severity}


# Nadi dosha detection: classical method uses nakshatra grouping (Adi/Madhya/Antya).
# Nadi Dosha considered present if both partners have same nadi.
# Here we only compute the person's nadi; the match engine compares them.
def detect_nadi(nakshatra_name: str):
    n = NADI_MAP.get(nakshatra_name, "Adi")
    return {"nadi": {"english": n, "hindi": NADI_HINDI.get(n, n)}}


# Kaal Sarp: simplified detection.
# Classical Kaal Sarp: when all planets (Sun..Sat+Moon+Mercury+Venus+Mars+Jupiter)
# are hemmed between Rahu and Ketu. We'll implement a practical test:
# - find sign index of Rahu and Ketu (1..12)
# - check if all planets (excluding Rahu/Ketu) fall in the zodiac arc from Rahu -> Ketu (clockwise)
# - if yes -> present True. Also return enclosed_signs for diagnostics.
# Note: this is a simplified but useful heuristic for many charts.
def _sign_name_to_num(sign_name: str):
    # Very simple mapping — expects English sign names spelled like "Aries", "Taurus", etc.
    MAP = {
        "Aries": 1, "Taurus": 2, "Gemini": 3, "Cancer": 4, "Leo": 5, "Virgo": 6,
        "Libra": 7, "Scorpio": 8, "Sagittarius": 9, "Capricorn": 10, "Aquarius": 11, "Pisces": 12
    }
    return MAP.get(sign_name, None)

def _is_between_cw(start: int, end: int, x: int):
    """
    Is x in the clockwise arc from start (exclusive) to end (exclusive)?
    Zodiac positions 1..12 are used. Handles wrap-around.
    """
    if start == end:
        # degenerate; consider not enclosed.
        return False
    cur = (start % 12) + 1
    while True:
        if cur == end:
            return False  # reached end without finding x
        if cur == x:
            return True
        cur = (cur % 12) + 1
        if cur == ((end % 12) + 1):
            break
    return False

def detect_kaal_sarp(planets: Dict[str, Any]):
    """
    Checks simplified Kaal Sarp presence and returns enclosed sign list.
    """
    try:
        rahu_sign = planets["rahu"]["sign"]["english"]
        ketu_sign = planets["ketu"]["sign"]["english"]
    except Exception:
        return {"present": False, "enclosed_signs": [], "notes": "Rahu/Ketu not available"}

    rahu_num = _sign_name_to_num(rahu_sign)
    ketu_num = _sign_name_to_num(ketu_sign)
    if rahu_num is None or ketu_num is None:
        return {"present": False, "enclosed_signs": [], "notes": "Unknown Rahu/Ketu sign"}

    enclosed = []
    all_planet_nums = []
    planet_keys = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"]
    for p in planet_keys:
        try:
            sign = planets[p]["sign"]["english"]
            sn = _sign_name_to_num(sign)
            if sn:
                all_planet_nums.append(sn)
        except Exception:
            continue

    # Check if all planets lie inside the arc from Rahu -> Ketu (clockwise)
    # Define function to check if sn is within arc from rahu_num to ketu_num (inclusive/exclusive adjusted)
    def inside_arc(start, end, value):
        # clockwise arc from start to end (exclusive end)
        cur = start
        while True:
            cur = (cur % 12) + 1
            if cur == end:
                return False
            if cur == value:
                return True
            if cur == ((end % 12) + 1):
                break
        return False

    all_inside = True
    for sn in all_planet_nums:
        if not inside_arc(rahu_num, ketu_num, sn):
            all_inside = False
        else:
            enclosed.append(sn)

    # convert enclosed numeric signs to names for reporting
    NUM_TO_SIGN = {
        1: "Aries", 2: "Taurus", 3: "Gemini", 4: "Cancer", 5: "Leo", 6: "Virgo",
        7: "Libra", 8: "Scorpio", 9: "Sagittarius", 10: "Capricorn", 11: "Aquarius", 12: "Pisces"
    }
    enclosed_signs = [NUM_TO_SIGN.get(n) for n in enclosed]

    return {
        "present": all_inside and len(enclosed_signs) > 0,
        "enclosed_signs": enclosed_signs,
        "notes": "Simplified Kaal Sarp detection"
    }


def compute_doshas(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Entrypoint — payload should contain:
      - planets: dict
      - nakshatra: { "english": "Ashwini" }
    Returns full dosha object expected by other modules.
    """
    planets = payload.get("planets", {})
    nak = None
    nak_info = payload.get("nakshatra")
    if isinstance(nak_info, dict):
        nak = nak_info.get("english")
    elif isinstance(nak_info, str):
        nak = nak_info
    else:
        nak = None

    # Mangal
    mangal = detect_mangal(planets)

    # Nadi
    nadi_obj = detect_nadi(nak if nak else "")

    # Kaal sarp
    kaal_sarp = detect_kaal_sarp(planets)

    # Pitra dosha – placeholder (can be computed later)
    pitra = {"present": False}

    return {
        "mangal_dosha": mangal,
        "nadi_dosha": nadi_obj,
        "kaal_sarp_dosha": kaal_sarp,
        "pitra_dosha": pitra
    }
