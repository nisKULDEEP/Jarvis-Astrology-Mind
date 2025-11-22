# astro/prediction/rules_dasha.py

def apply_dasha_rules(dasha, out):
    if not dasha:
        return
    
    planet = dasha["current_mahadasha"]["planet"]
    
    if planet == "Saturn":
        out.setdefault("career", []).append("Hard work period; slow progress")
    if planet == "Mars":
        out.setdefault("health", []).append("Avoid injuries today")
    if planet == "Jupiter":
        out.setdefault("finance", []).append("Good for wealth decisions")
    if planet == "Venus":
        out.setdefault("relationships", []).append("Harmony improves")
