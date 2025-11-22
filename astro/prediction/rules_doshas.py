# astro/prediction/rules_doshas.py

def apply_doshas_rules(kundali, out):
    dosha = kundali.get("dosha", {})
    
    if dosha.get("mangal_dosha", {}).get("present"):
        out.setdefault("relationships", []).append("Avoid anger and impulsive reactions")

    if dosha.get("nadi_dosha", {}).get("present"):
        out.setdefault("health", []).append("Energy fluctuations possible")
