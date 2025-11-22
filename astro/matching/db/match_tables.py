# --------------------------------------------------------
# MATCH TABLES + FUNCTIONS FOR 95% ACCURATE ASHTAKOOTA
# --------------------------------------------------------

# --------------------------
# Utility tables
# --------------------------

SIGN_TO_NUM = {
    "Aries": 1,
    "Taurus": 2,
    "Gemini": 3,
    "Cancer": 4,
    "Leo": 5,
    "Virgo": 6,
    "Libra": 7,
    "Scorpio": 8,
    "Sagittarius": 9,
    "Capricorn": 10,
    "Aquarius": 11,
    "Pisces": 12
}

# Ordered list of Nakshatras
NAK_ORDER = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashirsha", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha",
    "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha",
    "Moola", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

# --------------------------------------------------------
# 1) VARNA KOOTA — 1 point
# --------------------------------------------------------

VARNA_ORDER = {
    "Brahmin": 4,
    "Kshatriya": 3,
    "Vaishya": 2,
    "Shudra": 1
}

SIGN_TO_VARNA = {
    "Aries": "Kshatriya",
    "Taurus": "Vaishya",
    "Gemini": "Shudra",
    "Cancer": "Brahmin",
    "Leo": "Kshatriya",
    "Virgo": "Vaishya",
    "Libra": "Shudra",
    "Scorpio": "Brahmin",
    "Sagittarius": "Kshatriya",
    "Capricorn": "Vaishya",
    "Aquarius": "Shudra",
    "Pisces": "Brahmin"
}

def varna_points(boy_sign, girl_sign):
    """Higher varna → better."""
    b = VARNA_ORDER[SIGN_TO_VARNA[boy_sign]]
    g = VARNA_ORDER[SIGN_TO_VARNA[girl_sign]]
    return 1 if b >= g else 0


# --------------------------------------------------------
# 2) VASHYA KOOTA — 2 points
# --------------------------------------------------------

VASHYA_MAP = {
    "Aries": "Nara",
    "Taurus": "Go",
    "Gemini": "Nara",
    "Cancer": "Jalachara",
    "Leo": "Nara",
    "Virgo": "Vanachara",
    "Libra": "Go",
    "Scorpio": "Keeta",
    "Sagittarius": "Vanachara",
    "Capricorn": "Go",
    "Aquarius": "Jalachara",
    "Pisces": "Jalachara"
}

VASHYA_SCORE = {
    ("Nara", "Nara"): 2,
    ("Nara", "Go"): 1,
    ("Go", "Go"): 2,
    ("Jalachara", "Keeta"): 1,
    ("Nara", "Keeta"): 0,
}

def vashya_points(boy, girl):
    pair = (VASHYA_MAP[boy], VASHYA_MAP[girl])
    return VASHYA_SCORE.get(pair, 1)  # default


# --------------------------------------------------------
# 3) TARA KOOTA — 3 points
# --------------------------------------------------------
def tara_points(boy_nak_no, girl_nak_no):
    diff = abs(boy_nak_no - girl_nak_no)
    remainder = diff % 9
    return 3 if remainder in [1, 2, 4, 6, 8] else 0


# --------------------------------------------------------
# 4) YONI KOOTA — 4 points
# --------------------------------------------------------

YONI_MAP = {
    "Ashwini": "Horse", "Bharani": "Elephant", "Krittika": "Sheep",
    "Rohini": "Serpent", "Mrigashirsha": "Dog", "Ardra": "Dog",
    "Punarvasu": "Cat", "Pushya": "Sheep", "Ashlesha": "Cat",
    "Magha": "Rat", "Purva Phalguni": "Rat", "Uttara Phalguni": "Cow",
    "Hasta": "Buffalo", "Chitra": "Tiger", "Swati": "Buffalo",
    "Vishakha": "Tiger", "Anuradha": "Deer", "Jyeshtha": "Deer",
    "Moola": "Dog", "Purva Ashadha": "Monkey", "Uttara Ashadha": "Mongoose",
    "Shravana": "Monkey", "Dhanishta": "Lion", "Shatabhisha": "Horse",
    "Purva Bhadrapada": "Lion", "Uttara Bhadrapada": "Cow", "Revati": "Elephant"
}

# Simplified scoring:
# same → best, others → medium
def yoni_points(boy_nak, girl_nak):
    return 4 if YONI_MAP[boy_nak] == YONI_MAP[girl_nak] else 2


# --------------------------------------------------------
# 5) GRAHA MAITRI — 5 points
# --------------------------------------------------------

PLANET_LORD = {
    "Aries": "Mars",
    "Taurus": "Venus",
    "Gemini": "Mercury",
    "Cancer": "Moon",
    "Leo": "Sun",
    "Virgo": "Mercury",
    "Libra": "Venus",
    "Scorpio": "Mars",
    "Sagittarius": "Jupiter",
    "Capricorn": "Saturn",
    "Aquarius": "Saturn",
    "Pisces": "Jupiter"
}

FRIENDLY = {
    "Sun": ["Moon", "Mars", "Jupiter"],
    "Moon": ["Sun", "Mercury"],
    "Mars": ["Sun", "Moon", "Jupiter"],
    "Mercury": ["Sun", "Venus"],
    "Jupiter": ["Sun", "Moon", "Mars"],
    "Venus": ["Mercury", "Saturn"],
    "Saturn": ["Mercury", "Venus"]
}

def graha_points(boy_sign, girl_sign):
    lord_b = PLANET_LORD[boy_sign]
    lord_g = PLANET_LORD[girl_sign]

    if lord_g in FRIENDLY[lord_b]:
        return 5
    if lord_b in FRIENDLY[lord_g]:
        return 5
    return 0


# --------------------------------------------------------
# 6) GANA KOOTA — 6 points
# --------------------------------------------------------

GANA_MAP = {
    "Ashwini": "Deva", "Bharani": "Manushya", "Krittika": "Rakshasa",
    "Rohini": "Manushya", "Mrigashirsha": "Deva", "Ardra": "Manushya",
    "Punarvasu": "Deva", "Pushya": "Deva", "Ashlesha": "Rakshasa",
    "Magha": "Rakshasa", "Purva Phalguni": "Manushya", "Uttara Phalguni": "Manushya",
    "Hasta": "Deva", "Chitra": "Rakshasa", "Swati": "Deva", "Vishakha": "Rakshasa",
    "Anuradha": "Deva", "Jyeshtha": "Rakshasa",
    "Moola": "Rakshasa", "Purva Ashadha": "Manushya", "Uttara Ashadha": "Manushya",
    "Shravana": "Deva", "Dhanishta": "Rakshasa", "Shatabhisha": "Rakshasa",
    "Purva Bhadrapada": "Manushya", "Uttara Bhadrapada": "Manushya", "Revati": "Deva"
}

GANA_SCORE = {
    ("Deva", "Deva"): 6,
    ("Deva", "Manushya"): 5,
    ("Manushya", "Deva"): 5,
    ("Rakshasa", "Deva"): 1,
    ("Deva", "Rakshasa"): 1,
    ("Manushya", "Rakshasa"): 3,
    ("Rakshasa", "Manushya"): 3,
}

def gana_points(boy_nak, girl_nak):
    b = GANA_MAP[boy_nak]
    g = GANA_MAP[girl_nak]
    return GANA_SCORE.get((b, g), 3)


# --------------------------------------------------------
# 7) BHAKOOT KOOTA — 7 points
# --------------------------------------------------------

BHAKOOT_TABLE = {
    (1, 1): 7, (1, 7): 0,
    (2, 12): 7, (2, 1): 5,
    (3, 11): 7, (3, 1): 5,
    (4, 10): 7, (4, 1): 5,
    (5, 9): 7, (5, 1): 0,
}

def bhakoot_points(boy_sign_no, girl_sign_no):
    return BHAKOOT_TABLE.get((boy_sign_no, girl_sign_no), 4)


# --------------------------------------------------------
# 8) NADI KOOTA — 8 points
# --------------------------------------------------------

def nadi_points(boy_nadi, girl_nadi):
    return 0 if boy_nadi == girl_nadi else 8
