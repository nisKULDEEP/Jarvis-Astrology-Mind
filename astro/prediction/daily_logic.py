# astro/prediction/daily_logic.py

"""
Deterministic Rules for Daily Predictions.
Contains dictionaries and constants used by rules_engine.py.
"""

TITHI_GOOD = {
    "Pratipada": ["Good for starting routine work"],
    "Tritiya": ["Very good for new beginnings"],
    "Panchami": ["Good for learning & study"],
    "Saptami": ["Good for travel"],
    "Dashami": ["Success and recognition"],
    "Ekadashi": ["Excellent for spiritual practices"],
    "Dwadashi": ["Good for healing & charity"],
}

TITHI_AVOID = {
    "Chaturthi": ["Avoid major decisions"],
    "Ashtami": ["Emotional disturbance likely"],
    "Navami": ["Avoid risk-taking"],
    "Chaturdashi": ["Avoid aggression"],
    "Amavasya": ["Low clarity, heaviness"],
}

NAK_POSITIVE = {
    "Rohini": "Growth-oriented day",
    "Pushya": "Highly auspicious",
    "Hasta": "Good for creativity",
    "Anuradha": "Friendship improves",
    "Revati": "Good for travel & learning",
    "Ashwini": "Good for quick actions",
    "Mrigashirsha": "Good for research",
    "Punarvasu": "Good for renewal",
    "Chitra": "Good for design/arts",
    "Swati": "Good for business",
    "Shravana": "Good for listening/learning",
    "Dhanishta": "Good for music/wealth",
    "Shatabhisha": "Good for healing",
    "Uttara Bhadrapada": "Good for meditation",
}

NAK_NEGATIVE = {
    "Ardra": "Stress or mood swings possible",
    "Ashlesha": "Overthinking likely",
    "Magha": "Ego issues may rise",
    "Moola": "Sudden changes possible",
    "Bharani": "Avoid new beginnings",
    "Krittika": "Avoid arguments",
    "Jyeshtha": "Avoid conflicts",
    "Purva Ashadha": "Avoid confrontation",
    "Purva Bhadrapada": "Avoid anxiety",
}

YOGA_BAD = {
    "Atiganda": "Avoid risky activities",
    "Shoola": "Health care advised",
    "Vyaghata": "Avoid disputes",
    "Parigha": "Obstacles likely",
    "Vajra": "Avoid conflicts",
    "Vyatipata": "Avoid new ventures",
    "Vaidhriti": "Avoid new ventures",
}

YOGA_GOOD = {
    "Siddhi": "Success yoga today",
    "Shubha": "Good for new work",
    "Dhruva": "Stability",
    "Harshana": "Joy & positivity",
    "Vishkumbha": "Good for overcoming obstacles",
    "Preeti": "Good for love",
    "Ayushman": "Good for health",
    "Saubhagya": "Good luck",
    "Shobhana": "Good for beauty/arts",
    "Sukarma": "Good deeds",
    "Dhriti": "Patience pays off",
    "Vriddhi": "Growth",
    "Siddha": "Accomplishment",
    "Sadhya": "Achievable goals",
    "Shukla": "Clarity",
    "Brahma": "Knowledge",
    "Indra": "Leadership",
}

TRANSIT_MOOD_RULES = {
    "positive_houses": (1, 2, 5, 7, 9, 11),
    "negative_houses": (6, 8, 12),
}

TRANSIT_CAREER_RULES = {
    "sun_houses": (10, 11),
    "saturn_houses": (3, 6, 10, 11),
    "mercury_houses": (2, 3, 6, 10),
}

TRANSIT_RELATIONSHIP_RULES = {
    "venus_houses": (1, 5, 7, 11),
    "mars_conflict_houses": (1, 7, 8),
}
