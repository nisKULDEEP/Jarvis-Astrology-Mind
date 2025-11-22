# astro/prediction/rules_panchang.py

from .rules_engine import TITHI_GOOD, TITHI_AVOID, NAK_POSITIVE, NAK_NEGATIVE, YOGA_BAD, YOGA_GOOD

def apply_panchang_rules(panchang, out):

    # Tithi
    t = panchang["tithi"]["name"]
    for rule in TITHI_GOOD.get(t, []):
        out.setdefault("today_do", []).append(rule)
    for rule in TITHI_AVOID.get(t, []):
        out.setdefault("today_avoid", []).append(rule)

    # Nakshatra
    n = panchang["nakshatra"]["name"]
    if n in NAK_POSITIVE:
        out.setdefault("mood", []).append(NAK_POSITIVE[n])
    if n in NAK_NEGATIVE:
        out.setdefault("mood", []).append(NAK_NEGATIVE[n])

    # Yoga
    y = panchang["yoga"]["name"]
    if y in YOGA_BAD:
        out.setdefault("today_avoid", []).append(YOGA_BAD[y])
    if y in YOGA_GOOD:
        out.setdefault("today_do", []).append(YOGA_GOOD[y])

    # Karana
    k = panchang["karana"]["name"]
    if k == "Vishti":
        out.setdefault("today_avoid", []).append("Avoid travel & deals during Vishti")
    elif k in ("Bava", "Balava", "Kaulava", "Taitila"):
        out.setdefault("today_do", []).append("Good for routine work")
