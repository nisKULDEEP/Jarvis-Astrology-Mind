# astro/matching/match_report.py

"""
Match Report Generator
----------------------
Creates a structured, TOON-ready JSON report with:
- Core 36 Guna breakdown
- Personality bonus
- Advanced compatibility layers (Navamsa, Dasha, etc.)
- Remedies & verdicts
"""


def build_match_report(
    match_output,
    bonus_output,
    relation_output,
    remedies,
    boy_chart,
    girl_chart,
    advanced_metrics,
    final_scorecard,
):
    """Prepare the FINAL match JSON used by Node.js and Gemini."""

    return {
        "couple": {
            "boy_rashi": boy_chart["rashi"]["hindi"],
            "girl_rashi": girl_chart["rashi"]["hindi"],
            "boy_nakshatra": boy_chart["nakshatra"]["hindi"],
            "girl_nakshatra": girl_chart["nakshatra"]["hindi"]
        },

        "scores": {
            "guna_score_36": match_output["total_score"],
            "personality_bonus_6": bonus_output["total_bonus"],
            "combined_total_42": match_output["total_score"] + bonus_output["total_bonus"],
            "match_percentage": match_output["match_percentage"],
            "final_scorecard": final_scorecard,
        },

        "breakdown": {
            "guna": match_output["guna_breakdown"],
            "bonus": {
                "lagna_score": bonus_output["lagna_score"],
                "emotional_score": bonus_output["emotional_score"],
                "romantic_attraction": bonus_output["romantic_attraction"],
                "total_bonus": bonus_output["total_bonus"]
            }
        },

        "relationship_map": relation_output,

        "dosha_analysis": {
            "mangal_dosha": match_output["mangal_dosha"],
            "navamsa_manglik": advanced_metrics["navamsa"]["details"]["navamsa_manglik"],
            "papasamyam": advanced_metrics["papasamyam"],
        },

        "verdict": {
            "guna_verdict": match_output["final_verdict"],
            "bonus_insight": "Strong bonding" if bonus_output["total_bonus"] >= 5 else (
                "Good harmony" if bonus_output["total_bonus"] >= 3 else "Needs understanding"
            ),
        },

        "remedies": remedies,

        "advanced_analysis": advanced_metrics,

        "summary_instructions_for_gemini": {
            "tone": "Pandit Ji",
            "language": "Hindi",
            "style": "Traditional, blessings, astrological explanations",
            "output_format": "WhatsApp-friendly paragraphs",
            "use_sections": [
                "rashi compatibility",
                "nakshatra relationship",
                "36 guna result",
                "personality bonus",
                "navamsa insights",
                "dasha & transit outlook",
                "dosha explanation",
                "final verdict",
                "remedies"
            ]
        }
    }
