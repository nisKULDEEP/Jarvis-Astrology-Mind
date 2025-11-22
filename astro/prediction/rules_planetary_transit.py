# astro/prediction/rules_planetary_transit.py

PLANET_RULES = {
    "sun": {
        1: ["Confidence high, leadership improves"],
        2: ["Control speech; avoid arguments"],
        10: ["Recognition, promotion energy"],
    },
    "moon": {},   # already handled by moon-transit
    "mars": {
        1: ["Aggression possible — avoid fights"],
        6: ["Win over competitors"],
        12: ["Fatigue; avoid overexertion"],
    },
    "mercury": {
        2: ["Communication strong"],
        3: ["Study/work success"],
        7: ["Negotiate wisely"],
    },
    "jupiter": {
        2: ["Money gains, blessings"],
        5: ["Good luck increases"],
        11: ["Income rises"],
    },
    "venus": {
        1: ["Charm increases"],
        5: ["Romance favorable"],
        7: ["Partnership improves"],
    },
    "saturn": {
        1: ["Sade-sati impact: stay grounded"],
        3: ["Slow & steady progress"],
        10: ["Workload increases"],
    },
    "rahu": {
        6: ["Confusion possible"],
        8: ["Avoid risky decisions"],
    },
    "ketu": {
        4: ["Emotional detachment"],
        12: ["Spiritual inclination rises"],
    }
}


def apply_planetary_rules(transit, out):
    for planet, info in transit.items():
        if planet not in PLANET_RULES:
            continue
        house = info.get("house_from_lagna")
        if not house:
            continue
        effects = PLANET_RULES[planet].get(house, [])
        for e in effects:
            # spread across categories
            if planet in ("sun", "saturn", "mercury"):
                out.setdefault("career", []).append(e)
            elif planet in ("venus", "mars"):
                out.setdefault("relationships", []).append(e)
            elif planet in ("rahu", "ketu"):
                out.setdefault("general", []).append(e)
            else:
                out.setdefault("general", []).append(e)
