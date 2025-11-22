from .db.match_tables import (
    NAK_ORDER, SIGN_TO_NUM, varna_points, vashya_points, 
    tara_points, yoni_points, graha_points, gana_points, 
    bhakoot_points, nadi_points
)


def mangal_match(boy_chart, girl_chart):
    return {
        "boy_manglik": boy_chart["dosha"]["mangal_dosha"]["present"],
        "girl_manglik": girl_chart["dosha"]["mangal_dosha"]["present"],
        "compatible": (
            boy_chart["dosha"]["mangal_dosha"]["present"] ==
            girl_chart["dosha"]["mangal_dosha"]["present"]
        )
    }


def nadi_match(boy_chart, girl_chart):
    return {
        "boy_nadi": boy_chart["nakshatra"]["english"],
        "girl_nadi": girl_chart["nakshatra"]["english"],
        "compatible": True  # simplified
    }
  # <-- All scoring tables, maps & functions
                                  #     (varna_points, vashya_points, tara_points, etc.)

def compute_match(boy, girl):
    """
    Full astrologer-grade Ashtakoota matching engine (36 guna).
    boy & girl = FULL kundali chart json (not wrapped).
    """
    # Extract chart data if wrapped
    boy_chart = boy.get("chart", boy)
    girl_chart = girl.get("chart", girl)

    boy_sign = boy_chart["rashi"]["english"]
    girl_sign = girl_chart["rashi"]["english"]

    boy_nak = boy_chart["nakshatra"]["english"]
    girl_nak = girl_chart["nakshatra"]["english"]

    # Nakshatra index used in Tara (1–27)
    boy_nak_no = NAK_ORDER.index(boy_nak) + 1
    girl_nak_no = NAK_ORDER.index(girl_nak) + 1

    # -------------------------------
    # 1) Koota Calculations
    # -------------------------------

    varna = varna_points(boy_sign, girl_sign)
    vashya = vashya_points(boy_sign, girl_sign)
    tara = tara_points(boy_nak_no, girl_nak_no)
    yoni = yoni_points(boy_nak, girl_nak)
    graha = graha_points(boy_sign, girl_sign)
    gana = gana_points(boy_nak, girl_nak)

    bhakoot = bhakoot_points(
        SIGN_TO_NUM[boy_sign], 
        SIGN_TO_NUM[girl_sign]
    )

    nadi_boy = boy_chart["dosha"]["nadi_dosha"]["nadi"]["english"]
    nadi_girl = girl_chart["dosha"]["nadi_dosha"]["nadi"]["english"]
    nadi = nadi_points(nadi_boy, nadi_girl)

    # Total score (out of 36)
    total_score = (
        varna + vashya + tara + yoni +
        graha + gana + bhakoot + nadi
    )

    # -------------------------------
    # 2) Mangal & Compatibility Checks
    # -------------------------------
    mangal_boy = boy_chart["dosha"]["mangal_dosha"]["present"]
    mangal_girl = girl_chart["dosha"]["mangal_dosha"]["present"]

    mangal_match = (mangal_boy == mangal_girl)

    # -------------------------------
    # 3) Final Verdict
    # -------------------------------
    verdict = (
        "Excellent Match" if total_score >= 28 else
        "Very Good Match" if total_score >= 25 else
        "Good Match" if total_score >= 20 else
        "Average Match" if total_score >= 16 else
        "Not Recommended"
    )

    return {
        "guna_breakdown": {
            "varna": varna,
            "vashya": vashya,
            "tara": tara,
            "yoni": yoni,
            "graha_maitri": graha,
            "gana": gana,
            "bhakoot": bhakoot,
            "nadi": nadi
        },
        "total_score": total_score,
        "match_percentage": round((total_score / 36) * 100, 2),

        "mangal_dosha": {
            "boy": mangal_boy,
            "girl": mangal_girl,
            "compatible": mangal_match
        },

        "final_verdict": verdict
    }
