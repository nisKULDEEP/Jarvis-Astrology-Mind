# astro/matching/full_match.py

"""
Full matching layer implements:
- Personality compatibility (6 bonus points)
- Relationship map
- Advanced Navamsa/Dasha/Ashtakavarga/Rajju/Papasamyam/Transit analytics
- Weighted 100-point scorecard
"""


# ---------------------------------------------------------
# 1) PERSONALITY COMPATIBILITY (BONUS 6 POINTS)
# ---------------------------------------------------------

from astro.transit.marriage_transit_engine import evaluate_marriage_transit_window


def personality_score(a, b, max_points):
    """Scaled score for temperament differences"""
    diff = abs(a - b)
    score = max(max_points - diff, 0)
    return score


def compute_personality(boy_chart, girl_chart):
    """
    Compute 6 bonus personality points.
    Very similar to KP/modern astrologer observations:
    - Lagna compatibility
    - Moon emotional harmony
    - Venus/Mars attraction
    """

    # Numeric Zodiac mapping
    SIGN_NUM = {
        "Aries": 1, "Taurus": 2, "Gemini": 3, "Cancer": 4, "Leo": 5, "Virgo": 6,
        "Libra": 7, "Scorpio": 8, "Sagittarius": 9, "Capricorn": 10, 
        "Aquarius": 11, "Pisces": 12
    }

    # --- Extract Signs ---
    lag_b = SIGN_NUM[boy_chart["lagna"]["english"]]
    lag_g = SIGN_NUM[girl_chart["lagna"]["english"]]

    moon_b = SIGN_NUM[boy_chart["rashi"]["english"]]
    moon_g = SIGN_NUM[girl_chart["rashi"]["english"]]

    ven_b = SIGN_NUM[boy_chart["planets"]["venus"]["sign"]["english"]]
    ven_g = SIGN_NUM[girl_chart["planets"]["venus"]["sign"]["english"]]

    mar_b = SIGN_NUM[boy_chart["planets"]["mars"]["sign"]["english"]]
    mar_g = SIGN_NUM[girl_chart["planets"]["mars"]["sign"]["english"]]

    # --- Compatibility Scores ---
    lagna_comp = personality_score(lag_b, lag_g, 2)
    emotional_comp = personality_score(moon_b, moon_g, 2)
    attraction = personality_score(ven_b, mar_g, 2)

    total = lagna_comp + emotional_comp + attraction

    return {
        "lagna_score": lagna_comp,
        "emotional_score": emotional_comp,
        "romantic_attraction": attraction,
        "total_bonus": total,
        "max_bonus": 6
    }


# ---------------------------------------------------------
# 2) RELATIONSHIP MAP (Qualitative Outlook)
# ---------------------------------------------------------

def relationship_map(boy_chart, girl_chart):
    """
    Describe emotional, romantic & long-term compatibility.
    Uses:
    - Moon sign psychology
    - Venus/Mars chemistry
    - Lagna dynamics
    """

    boy_rashi = boy_chart["rashi"]["english"]
    girl_rashi = girl_chart["rashi"]["english"]

    boy_lagna = boy_chart["lagna"]["english"]
    girl_lagna = girl_chart["lagna"]["english"]

    # Psychology map (simplified astrologer patterns)
    emotional_pairings = {
        ("Cancer", "Pisces"): "Extremely nurturing, spiritual harmony",
        ("Aries", "Leo"): "Strong leadership, high passion",
        ("Gemini", "Libra"): "Great communication, social harmony",
        ("Virgo", "Taurus"): "Stable, practical & long-term",
        ("Cancer", "Scorpio"): "Deep emotional bonding"
    }

    emo_match = emotional_pairings.get((boy_rashi, girl_rashi)) or \
                emotional_pairings.get((girl_rashi, boy_rashi)) or \
                "Balanced but needs understanding"

    romantic = "Strong attraction" if (
        boy_chart["planets"]["venus"]["sign"]["english"] ==
        girl_chart["planets"]["mars"]["sign"]["english"]
    ) else "Normal marital chemistry"

    stability = (
        "Stable & supportive partnership"
        if boy_lagna == girl_lagna
        else "Complementary nature, requires mutual respect"
    )

    return {
        "emotional": emo_match,
        "romantic": romantic,
        "long_term": stability
    }


# ---------------------------------------------------------
# 3) OFFICIAL GUNA VERDICT (36 Guna Category)
# ---------------------------------------------------------

def verdict_from_guna(score):
    if score >= 30:
        return "Excellent Match"
    elif score >= 25:
        return "Very Good Match"
    elif score >= 20:
        return "Good Match"
    elif score >= 16:
        return "Average Match"
    return "Not Recommended"


# ---------------------------------------------------------
# 4) INSIGHT BASED ON BONUS PERSONALITY SCORE
# ---------------------------------------------------------

def insight_from_bonus(bonus):
    if bonus >= 5:
        return "Strong compatibility, supportive bonding"
    elif bonus >= 3:
        return "Good chemistry, manageable differences"
    return "Needs maturity & patience for long-term harmony"


def classify_final_score(score):
    if score >= 85:
        return "Astrologer Approved"
    if score >= 70:
        return "Highly Compatible"
    if score >= 55:
        return "Balanced with Remedies"
    return "Needs Guidance"


# ---------------------------------------------------------
# 5) MAIN ORCHESTRATOR FOR FULL MATCHING
# ---------------------------------------------------------

def compute_full_matching(boy_chart, girl_chart):
    """
    Main orchestrator for complete kundli matching.
    Takes boy and girl charts, returns complete match analysis.
    
    This function coordinates all matching components:
    - 36 Guna matching
    - Personality bonus
    - Relationship mapping
    - Remedies
    - Final report
    - AI summary
    """
    from .match import compute_match
    from .match_report import build_match_report
    from .match_remedies import compute_remedies
    from .navamsa_match import evaluate_navamsa_compatibility
    from .dasha_compatibility import evaluate_dasha_compatibility
    from .ashtakavarga import evaluate_ashtakavarga
    from .rajju import evaluate_rajju
    from .papasamyam import evaluate_papasamyam
    from astro.transit.marriage_transit_engine import evaluate_transit_window
    from astro.ai.generate_marriage_summary import generate_marriage_summary
    
    # 1) Official 36 Guna Match
    guna_out = compute_match(boy_chart, girl_chart)
    
    # 2) Personality Bonus Match (extra 6)
    bonus_out = compute_personality(boy_chart, girl_chart)

    # 3) 7-Planet Marriage Transit Score (max 10)
    transit_out = evaluate_marriage_transit_window(
        boy_chart,
        girl_chart
    )
    
    # 4) Emotional + Romantic Relationship Map
    relation_out = relationship_map(boy_chart, girl_chart)
    
    # 5) Advanced Compatibility Layers
    navamsa_out = evaluate_navamsa_compatibility(boy_chart, girl_chart)
    dasha_out = evaluate_dasha_compatibility(boy_chart, girl_chart)
    ashtakavarga_out = evaluate_ashtakavarga(boy_chart, girl_chart)
    rajju_out = evaluate_rajju(boy_chart, girl_chart)
    papasamyam_out = evaluate_papasamyam(boy_chart, girl_chart)
    transit_out = evaluate_transit_window(boy_chart, girl_chart)

    advanced_metrics = {
        "navamsa": navamsa_out,
        "dasha": dasha_out,
        "ashtakavarga": ashtakavarga_out,
        "rajju": rajju_out,
        "papasamyam": papasamyam_out,
        "transit": transit_out,
    }

    # 6) Remedies Engine
    remedies = compute_remedies(guna_out, bonus_out)

    def scale(score, actual_max, target_weight):
        if not actual_max:
            return 0.0
        return round((score / actual_max) * target_weight, 2)

    guna_component = scale(guna_out["total_score"], 36, 50)
    navamsa_component = scale(navamsa_out["score"], navamsa_out["max_score"], 20)
    dasha_component = scale(dasha_out["score"], dasha_out["max_score"], 10)
    ashta_component = scale(ashtakavarga_out["score"], ashtakavarga_out["max_score"], 10)
    transit_component = scale(transit_out["score"], transit_out["max_score"], 5)
    stability_raw = rajju_out["score"] + papasamyam_out["score"]
    stability_component = scale(stability_raw, 5, 5)

    total_hundred = round(
        guna_component + navamsa_component + dasha_component +
        ashta_component + transit_component + stability_component,
        2,
    )

    final_scorecard = {
        "total_out_of_100": total_hundred,
        "components": {
            "guna_50": guna_component,
            "navamsa_20": navamsa_component,
            "dasha_10": dasha_component,
            "ashtakavarga_10": ashta_component,
            "transit_5": transit_component,
            "rajju_papasamyam_5": stability_component,
        },
        "classification": classify_final_score(total_hundred),
    }

    # 7) Build Final JSON Report
    report = build_match_report(
        guna_out,
        bonus_out,
        transit_out,
        relation_out,
        remedies,
        boy_chart,
        girl_chart,
        advanced_metrics,
        final_scorecard,
    )
    
    # 8) Gemini Final Summary (Pandit Ji Style)
    summary = generate_marriage_summary(report)
    
    # Return complete result
    return {
        "status": "success",
        "match_report": report,
        "pandit_summary": summary
    }
