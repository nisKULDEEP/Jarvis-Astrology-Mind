# astro/prediction/rules_yogas.py

def apply_yogas_rules(kundali, out):
    yogas = kundali.get("yogas", {})
    
    if yogas.get("gaja_kesari", {}).get("present"):
        out.setdefault("general", []).append("Gaja Kesari Yoga: blessings active today")

    if yogas.get("vipreet_raj_yoga", {}).get("present"):
        out.setdefault("career", []).append("Unexpected opportunity possible")
