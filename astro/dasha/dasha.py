# astro/dasha.py
import datetime

# Vimshottari Dasha sequence (120 years)
DASHA_ORDER = [
    ("Ketu", 7),
    ("Venus", 20),
    ("Sun", 6),
    ("Moon", 10),
    ("Mars", 7),
    ("Rahu", 18),
    ("Jupiter", 16),
    ("Saturn", 19),
    ("Mercury", 17)
]


# Nakshatra → Starting Dasha Mapping
START_DASHA_MAP = {
    "Ashwini": "Ketu",
    "Bharani": "Venus",
    "Krittika": "Sun",
    "Rohini": "Moon",
    "Mrigashirsha": "Mars",
    "Ardra": "Rahu",
    "Punarvasu": "Jupiter",
    "Pushya": "Saturn",
    "Ashlesha": "Mercury",
    "Magha": "Ketu",
    "Purva Phalguni": "Venus",
    "Uttara Phalguni": "Sun",
    "Hasta": "Moon",
    "Chitra": "Mars",
    "Swati": "Rahu",
    "Vishakha": "Jupiter",
    "Anuradha": "Saturn",
    "Jyeshtha": "Mercury",
    "Moola": "Ketu",
    "Purva Ashadha": "Venus",
    "Uttara Ashadha": "Sun",
    "Shravana": "Moon",
    "Dhanishta": "Mars",
    "Shatabhisha": "Rahu",
    "Purva Bhadrapada": "Jupiter",
    "Uttara Bhadrapada": "Saturn",
    "Revati": "Mercury"
}


def add_years(date, years):
    try:
        return date.replace(year=date.year + years)
    except:
        # for leap year edge cases
        return date + (datetime.date(date.year + years, 3, 1) - datetime.date(date.year, 3, 1))


def generate_mahadasha(dob, nakshatra):
    start_dasha = START_DASHA_MAP[nakshatra]

    # Convert dob string -> date object
    dob_dt = datetime.datetime.strptime(dob, "%Y-%m-%d").date()

    # Find index of starting dasha
    start_index = next(i for i, (d, _) in enumerate(DASHA_ORDER) if d == start_dasha)

    mahadashas = []
    current_date = dob_dt

    # Loop all 9 dashas
    for i in range(9):
        dasha_name, years = DASHA_ORDER[(start_index + i) % 9]

        start = current_date
        end = add_years(start, years)

        mahadashas.append({
            "planet": dasha_name,
            "start": str(start),
            "end": str(end),
            "years": years
        })

        current_date = end

    return mahadashas


def generate_antardasha(mahadasha_start, mahadasha_end, planet):
    start = datetime.datetime.strptime(mahadasha_start, "%Y-%m-%d").date()
    end = datetime.datetime.strptime(mahadasha_end, "%Y-%m-%d").date()
    total_days = (end - start).days

    # each AD is MD_years * (sublord_years / 120)
    antardashas = []
    current = start

    for sublord, sub_years in DASHA_ORDER:
        proportion = sub_years / 120
        sub_days = int(total_days * proportion)

        ad_start = current
        ad_end = ad_start + datetime.timedelta(days=sub_days)

        antardashas.append({
            "planet": planet + "/" + sublord,
            "start": str(ad_start),
            "end": str(ad_end)
        })

        current = ad_end

    return antardashas


def current_dasha(mahadashas):
    today = datetime.date.today()

    for md in mahadashas:
        s = datetime.datetime.strptime(md["start"], "%Y-%m-%d").date()
        e = datetime.datetime.strptime(md["end"], "%Y-%m-%d").date()

        if s <= today <= e:
            return md

    return None


def compute_dasha(chart):
    dob = chart["dob"]
    nak = chart["nakshatra"]["english"]

    # Step 1: Generate All MahaDashas
    md_list = generate_mahadasha(dob, nak)

    # Step 2: Identify Current Mahadasha
    running_md = current_dasha(md_list)

    # Step 3: Generate Antardasha for current MD
    ad_list = generate_antardasha(
        running_md["start"], 
        running_md["end"], 
        running_md["planet"]
    )

    return {
        "mahadasha": md_list,
        "current_mahadasha": running_md,
        "antardasha": ad_list
    }
