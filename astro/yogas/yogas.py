# astro/yogas.py

def gaja_kesari(planets):
    """ Moon in Kendra from Jupiter = Gaja Kesari Yoga """
    moon_house = planets["moon"]["house"]
    jup_house = planets["jupiter"]["house"]
    
    kendra = [1, 4, 7, 10]
    
    diff = abs(moon_house - jup_house)
    diff = diff if diff <= 6 else 12 - diff
    
    present = diff in [1, 3, 4, 6]  # wide range
    
    return {
        "present": present,
        "moon_house": moon_house,
        "jupiter_house": jup_house
    }


def budha_aditya(planets):
    """ Sun + Mercury close = Budha-Aditya Yoga """
    sun_sign = planets["sun"]["sign"]["english"]
    mer_sign = planets["mercury"]["sign"]["english"]
    
    present = (sun_sign == mer_sign)
    
    return {
        "present": present,
        "sun_sign": sun_sign,
        "mer_sign": mer_sign
    }


def chandra_mangal(planets):
    """ Moon + Mars in same house or mutual aspect """
    moon_house = planets["moon"]["house"]
    mars_house = planets["mars"]["house"]

    present = (moon_house == mars_house)
    
    return {
        "present": present,
        "moon_house": moon_house,
        "mars_house": mars_house
    }


def vipreet_raj_yoga(planets):
    """
    Vipreet Raj Yoga happens when:
    Lords of 6, 8, 12 sit in each other's houses or in 6/8/12.
    This is a simplified version.
    """
    malefic_houses = [6, 8, 12]

    vipreet = {
        "present": False,
        "reasons": []
    }

    for pname, p in planets.items():
        if p["house"] in malefic_houses:
            vipreet["present"] = True
            vipreet["reasons"].append(f"{pname} in house {p['house']}")

    return vipreet


def dhana_yoga(planets):
    """
    Dhana Yoga: connection between 2, 5, 9, 11 houses
    Simplified check: any two planets in these houses.
    """
    wealth_houses = [2, 5, 9, 11]
    count = 0

    for pname, p in planets.items():
        if p["house"] in wealth_houses:
            count += 1

    return {
        "present": count >= 2,
        "count": count
    }


def raja_yoga(planets):
    """
    Raja Yoga: Kendra (1,4,7,10) + Trikona (1,5,9)
    Simplified: any planet in 1,5,9 & any planet in 1,4,7,10
    """
    kendra = [1,4,7,10]
    trikona = [1,5,9]

    kendra_flag = False
    trikona_flag = False

    for pname, p in planets.items():
        if p["house"] in kendra:
            kendra_flag = True
        if p["house"] in trikona:
            trikona_flag = True

    return {
        "present": kendra_flag and trikona_flag
    }


def compute_yogas(planets):
    """ Combine all yogas """
    return {
        "gaja_kesari": gaja_kesari(planets),
        "budha_aditya": budha_aditya(planets),
        "chandra_mangal": chandra_mangal(planets),
        "vipreet_raj_yoga": vipreet_raj_yoga(planets),
        "dhana_yoga": dhana_yoga(planets),
        "raja_yoga": raja_yoga(planets)
    }
