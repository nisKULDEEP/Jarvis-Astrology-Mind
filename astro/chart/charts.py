import time
from geopy.geocoders import Nominatim
from flatlib.chart import Chart
from flatlib.datetime import Datetime
from flatlib.geopos import GeoPos
from flatlib import const
from astro.dosha.dosha import compute_doshas
from astro.dasha.dasha import compute_dasha
from astro.yogas.yogas import compute_yogas
from astro.core.maps import SIGN_MAP, NAK_MAP

geolocator = Nominatim(user_agent="jarvis-astro")


def get_lat_lon(place: str):
    try:
        loc = geolocator.geocode(place)
        return loc.latitude, loc.longitude
    except:
        raise Exception(f"Unable to resolve location: {place}")


def get_chart(dob: str, birth_time: str, birth_place: str):
    """
    Generate a complete birth chart.
    
    Args:
        dob: Date of birth in format "YYYY-MM-DD"
        birth_time: Time of birth in format "HH:MM"
        birth_place: Either city name or dict with lat/lon
        
    Returns:
        dict: Complete birth chart data
    """
    # Handle location
    if isinstance(birth_place, dict):
        lat = birth_place.get('lat')
        lon = birth_place.get('lon')
        if lat is None or lon is None:
            raise ValueError("Location dict must contain 'lat' and 'lon' keys")
    else:
        lat, lon = get_lat_lon(birth_place)

    year, month, day = dob.split("-")
    hour, minute = birth_time.split(":")

    # Flatlib Datetime expects format: 'YYYY/MM/DD', 'HH:MM', 'timezone'
    dt = Datetime(f'{year}/{month}/{day}', f'{hour}:{minute}', '+05:30')
    pos = GeoPos(lat, lon)
    # Use Whole Sign house system (default) instead of Placidus
    chart = Chart(dt, pos, hsys=const.HOUSES_WHOLE_SIGN)

    # Lagna (Ascendant)
    asc = chart.getAngle(const.ASC)
    lagna_sign = asc.sign
    lagna_degree = round(asc.lon % 30, 2)
    lagna_longitude = round(asc.lon % 360, 2)

    # Moon
    moon = chart.getObject(const.MOON)
    moon_sign = moon.sign
    moon_long = moon.lon

    # Nakshatra
    nak_index = int((moon_long % 360) / (360 / 27))
    nak_eng = list(NAK_MAP.keys())[nak_index]
    nak_hin = NAK_MAP[nak_eng]
    pada = int(((moon_long % (360/27)) / (360/108))) + 1

    # Planets
    planet_mapping = {
        "sun": const.SUN,
        "moon": const.MOON,
        "mars": const.MARS,
        "mercury": const.MERCURY,
        "jupiter": const.JUPITER,
        "venus": const.VENUS,
        "saturn": const.SATURN,
        "rahu": const.NORTH_NODE,
        "ketu": const.SOUTH_NODE
    }
    planets = {}

    for pname, pconst in planet_mapping.items():
        p = chart.getObject(pconst)
        sign_eng = p.sign
        house_obj = chart.houses.getObjectHouse(p)
        house_number = int(house_obj.id.replace("House", ""))
        planets[pname] = {
            "sign": {
                "english": sign_eng,
                "hindi": SIGN_MAP.get(sign_eng, sign_eng)
            },
            "degree": round(p.lon % 30, 2),
            "house": house_number
        }

    # Houses - using Whole Sign system
    # In Whole Sign houses, each house corresponds to one sign starting from Ascendant
    houses = {}
    sign_order = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", 
                  "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    
    # Find the index of the lagna sign
    lagna_index = sign_order.index(lagna_sign)
    
    for h in range(1, 13):
        # Calculate which sign this house falls in (whole sign system)
        house_sign_index = (lagna_index + h - 1) % 12
        house_sign = sign_order[house_sign_index]
        houses[str(h)] = {
            "english": house_sign,
            "hindi": SIGN_MAP.get(house_sign, house_sign)
        }

    return {
        "dob": dob,
        "birth_time": birth_time,
        "birth_place": birth_place,

        "rashi": {
            "english": moon_sign,
            "hindi": SIGN_MAP[moon_sign]
        },

        "lagna": {
            "english": lagna_sign,
            "hindi": SIGN_MAP[lagna_sign],
            "degree": lagna_degree,
            "longitude": lagna_longitude
        },

        "nakshatra": {
            "english": nak_eng,
            "hindi": nak_hin,
            "pada": pada
        },

        "planets": planets,
        "houses": houses,
        "dosha": compute_doshas({
            "planets": planets,
            "nakshatra": {
                "english": nak_eng
            }
        }),
        "dasha": compute_dasha({
        "dob": dob,
        "nakshatra": { "english": nak_eng }
        }),
        "yogas": compute_yogas(planets),
        "meta": {
            "generated_at": int(time.time()),
            "engine": "Flatlib + PySwisseph"
        }
    }
