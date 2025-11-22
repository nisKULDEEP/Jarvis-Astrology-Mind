# astro/prediction/rules_moon_transit.py

MOON_TRANSIT_RULES = {
    1: ["Mind sensitive, emotions high today."],
    2: ["Expenses may rise, avoid impulsive spending."],
    3: ["Courage, communication & meetings will go well."],
    4: ["Domestic stress possible, stay calm."],
    5: ["Love, creativity, children-related joy."],
    6: ["Stress, fatigue possible. Avoid overwork."],
    7: ["Partnerships active; good day for bonding."],
    8: ["Unexpected delays & mood swings possible."],
    9: ["Luck improves; good day for learning/travel."],
    10: ["Career progress, recognition, authority."],
    11: ["Financial gains, wishes fulfilled."],
    12: ["Mind wandering; avoid major decisions."],
}


def apply_moon_rules(transit, out):
    house = transit["moon"]["house_from_moon"]
    hits = MOON_TRANSIT_RULES.get(house, [])
    for h in hits:
        out.setdefault("mood", []).append(h)
