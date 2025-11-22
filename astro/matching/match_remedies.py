# astro/matching/match_remedies.py

"""
Match Remedies Engine
---------------------
Generates traditional Vedic remedies based on:
- Mangal Dosha (Boy/Girl)
- Nadi Dosha
- Bhakoot mismatch
- Emotional compatibility (Moon mismatch)
- Venus/Mars romantic imbalance
- Personality Bonus score
- Generic marriage-strengthening rituals
"""

def mangal_remedy(boy_manglik, girl_manglik):
    if not boy_manglik and not girl_manglik:
        return None

    if boy_manglik and girl_manglik:
        return {
            "type": "mangal_dosha",
            "severity": "balanced",
            "remedies": [
                "Tuesday ko Hanuman Chalisa ka paath karein.",
                "Mangal Grah Shanti Puja karva sakte hain.",
                "Kumkum aur Lal Chandan se Mangal Shanti Deep jalana shubh hota hai."
            ]
        }

    return {
        "type": "mangal_dosha",
        "severity": "imbalanced",
        "remedies": [
            "Mangal Badha nivaran ke liye Hanuman ji ka varamala path karein.",
            "Navgrah Shanti Puja karna uttam rahega.",
            "Somvaar ko Shivling par jal chadhaayein.",
        ]
    }


def nadi_remedy(boy_nadi, girl_nadi):
    """If both nadi same → conflict."""
    if boy_nadi != girl_nadi:
        return None

    return {
        "type": "nadi_dosha",
        "severity": "high",
        "remedies": [
            "Nadi Dosha ke nivaran ke liye 'Nadi Dosh Nivaran Puja' karva sakte hain.",
            "Ek dusre ko tulsi mala uphaar dena shubh hota hai.",
            "Gaushala me daan karna nadi dosh kam karta hai."
        ]
    }


def bhakoot_remedy(score):
    if score >= 4:  # safe
        return None

    return {
        "type": "bhakoot_dosh",
        "severity": "medium",
        "remedies": [
            "Bhakoot dosh ke liye ‘Uma–Maheshwari Puja’ karana shubh hota hai.",
            "Somvaar ko Shiv–Parvati ko safed pushp chadhaayein.",
            "Dono ek saath rudraksha dharan kar sakte hain."
        ]
    }


def emotional_remedy(moon_score):
    # If moon mismatch high (emotional mismatch)
    if moon_score >= 2:
        return None

    return {
        "type": "emotional_mismatch",
        "severity": "low",
        "remedies": [
            "Somvaar ko chandra devta ko doodh se arghya de.",
            "Ek dusre ke saath shanti aur dhairy se baat karein.",
            "Dono ko shaant sangit ya dhyan sath me karna uchit rahega."
        ]
    }


def romantic_remedy(attraction_score):
    if attraction_score >= 2:
        return None

    return {
        "type": "romantic_balance",
        "severity": "medium",
        "remedies": [
            "Shukra grah shanti ke liye Friday ko chandi ka daan karein.",
            "Dono ek saath dhoop deep jalaye — Shukra sudhar hota hai.",
            "Prem aur samvedana badhane ke liye 'Om Shukraya Namah' ka jaap karein."
        ]
    }


def generic_marriage_boosters():
    """Always added unless major dosha overrides it."""
    return {
        "type": "general_marriage_happiness",
        "severity": "universal",
        "remedies": [
            "Grihastha sukha ke liye har Shukrawar ko kam se kam ek deepak jalayein.",
            "Ghar me Tulsi ka paudha rakhein.",
            "Har mahine ek baar Shiv–Parvati ko jal aur doodh chadhaayein.",
            "Dono saath me ek baar Sunderkand ka paath karein."
        ]
    }


def compute_remedies(match_output, bonus_output):
    """
    Central function to recommend remedies.
    Inputs:
      match_output = 36 guna + dosha + verdict
      bonus_output = personality bonus + emotional/romantic
    """

    remedies = []

    # 1) Manglik
    m = mangal_remedy(
        match_output["mangal_dosha"]["boy"],
        match_output["mangal_dosha"]["girl"]
    )
    if m:
        remedies.append(m)

    # 2) Nadi
    boy_nadi = match_output["guna_breakdown"]["nadi"]
    # nadi score: if 0 → nadi dosh
    if boy_nadi == 0:
        remedies.append({
            "type": "nadi_dosha",
            "severity": "high",
            "remedies": [
                "Nadi Dosh ke nivaran ke liye Nadi Dosh Nivaran Puja karein.",
                "Tulsi ke paudhe ki seva karein.",
                "Ek dusre ko chandan ki mala uphaar de."
            ]
        })

    # 3) Bhakoot
    bh = bhakoot_remedy(match_output["guna_breakdown"]["bhakoot"])
    if bh:
        remedies.append(bh)

    # 4) Emotional (Moon)
    emo = emotional_remedy(bonus_output["emotional_score"])
    if emo:
        remedies.append(emo)

    # 5) Attraction (Venus–Mars)
    rom = romantic_remedy(bonus_output["romantic_attraction"])
    if rom:
        remedies.append(rom)

    # Always add general boosters
    remedies.append(generic_marriage_boosters())

    return remedies
