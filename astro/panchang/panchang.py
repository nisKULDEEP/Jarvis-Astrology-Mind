# astro/panchang/panchang.py  (PRODUCTION CLEAN VERSION)

from __future__ import annotations
from datetime import datetime, timedelta, date
from typing import Any, Dict, Optional, Tuple, Union
import pytz

import swisseph as swe
from timezonefinder import TimezoneFinder

from astro.core.utils import get_lat_lon, jd_to_time

# ----------------------------------------------------
# CONSTANTS
# ----------------------------------------------------
EPHE_FLAGS = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
_TZ_FINDER = TimezoneFinder()

TITHI_NAMES = [
    "Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami","Shashthi","Saptami",
    "Ashtami","Navami","Dashami","Ekadashi","Dwadashi","Trayodashi","Chaturdashi",
    "Purnima","Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami","Shashthi",
    "Saptami","Ashtami","Navami","Dashami","Ekadashi","Dwadashi","Trayodashi",
    "Chaturdashi","Amavasya"
]

NAKSHATRA_NAMES = [
    "Ashwini","Bharani","Krittika","Rohini","Mrigashirsha","Ardra","Punarvasu",
    "Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra",
    "Swati","Vishakha","Anuradha","Jyeshtha","Moola","Purva Ashadha","Uttara Ashadha",
    "Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"
]

YOGA_NAMES = [
    "Vishkumbha","Preeti","Ayushman","Saubhagya","Shobhana","Atiganda","Sukarma",
    "Dhriti","Shoola","Ganda","Vriddhi","Dhruva","Vyaghata","Harshana","Vajra",
    "Siddhi","Vyatipata","Variyana","Parigha","Shiva","Siddha","Sadhya","Shubha",
    "Shukla","Brahma","Indra","Vaidhriti"
]

KARANA_NAMES = [
    "Bava","Balava","Kaulava","Taitila","Garaja","Vanija","Vishti",
    "Shakuni","Chatushpada","Naga","Kimstughna"
]

WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Hora sequence (Speed order: Saturn, Jupiter, Mars, Sun, Venus, Mercury, Moon)
# But usually listed as: Sun, Venus, Mercury, Moon, Saturn, Jupiter, Mars (for calculation)
HORA_SEQUENCE = ["Sun","Venus","Mercury","Moon","Saturn","Jupiter","Mars"]

# Mapping Weekday (0=Mon, 6=Sun) to Starting Planet for Hora
WEEKDAY_HORA_START = {
    0: "Moon",      # Monday
    1: "Mars",      # Tuesday
    2: "Mercury",   # Wednesday
    3: "Jupiter",   # Thursday
    4: "Venus",     # Friday
    5: "Saturn",    # Saturday
    6: "Sun"        # Sunday
}

RAHU_SLOTS = {0:2,1:7,2:5,3:6,4:4,5:3,6:8}
YAMAGANDA_SLOTS = {0:4,1:3,2:2,3:1,4:7,5:6,6:5}
GULIKA_SLOTS = {0:6,1:5,2:4,3:3,4:2,5:1,6:7}

# Nature Mappings
NAKSHATRA_NATURE = {
    "Ashwini": "Gentle", "Bharani": "Fierce", "Krittika": "Mixed", "Rohini": "Fixed",
    "Mrigashirsha": "Gentle", "Ardra": "Sharp", "Punarvasu": "Movable", "Pushya": "Gentle",
    "Ashlesha": "Sharp", "Magha": "Fierce", "Purva Phalguni": "Fierce", "Uttara Phalguni": "Fixed",
    "Hasta": "Gentle", "Chitra": "Soft", "Swati": "Movable", "Vishakha": "Mixed",
    "Anuradha": "Gentle", "Jyeshtha": "Sharp", "Moola": "Sharp", "Purva Ashadha": "Fierce",
    "Uttara Ashadha": "Fixed", "Shravana": "Movable", "Dhanishta": "Movable", "Shatabhisha": "Movable",
    "Purva Bhadrapada": "Fierce", "Uttara Bhadrapada": "Fixed", "Revati": "Gentle"
}

TITHI_NATURE = {
    "Pratipada": "Nanda", "Dwitiya": "Bhadra", "Tritiya": "Jaya", "Chaturthi": "Rikta", "Panchami": "Purna",
    "Shashthi": "Nanda", "Saptami": "Bhadra", "Ashtami": "Jaya", "Navami": "Rikta", "Dashami": "Purna",
    "Ekadashi": "Nanda", "Dwadashi": "Bhadra", "Trayodashi": "Jaya", "Chaturdashi": "Rikta", "Purnima": "Purna",
    "Amavasya": "Purna"
}

# ----------------------------------------------------
# PUBLIC ENTRYPOINT
# ----------------------------------------------------

def get_panchang(date_str: str, location: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
    t0 = datetime.utcnow()

    target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    lat, lon = get_lat_lon(location)
    tz_name = _resolve_tz(location, lat, lon)
    tz = pytz.timezone(tz_name)

    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    swe.set_topo(lon, lat, 0)

    jd0 = _local_midnight_jd(target_date, tz)
    sun_long = _sidereal(jd0, swe.SUN)
    moon_long = _sidereal(jd0, swe.MOON)

    tithi_no = calculate_tithi(moon_long, sun_long)
    naksh = calculate_nakshatra(moon_long)
    yoga = calculate_yoga(moon_long, sun_long)
    karana = calculate_karana(tithi_no)

    sr_jd, ss_jd = _rise_set(jd0, swe.SUN, lat, lon)
    mr_jd, ms_jd = _rise_set(jd0, swe.MOON, lat, lon)
    next_sr_jd, _ = _rise_set(jd0 + 1, swe.SUN, lat, lon)

    sr_dt = _jd_to_dt(sr_jd, tz)
    ss_dt = _jd_to_dt(ss_jd, tz)
    next_sr_dt = _jd_to_dt(next_sr_jd, tz)

    _fix_day(sr_dt, ss_dt)

    weekday_idx = target_date.weekday() # 0=Mon, 6=Sun
    
    rahu = _segment(sr_dt, ss_dt, weekday_idx, RAHU_SLOTS)
    gulika = _segment(sr_dt, ss_dt, weekday_idx, GULIKA_SLOTS)
    yamaganda = _segment(sr_dt, ss_dt, weekday_idx, YAMAGANDA_SLOTS)

    abhijit = _abhijit(sr_dt, ss_dt)
    brahma = _brahma(sr_dt)
    hora = _horas(sr_dt, ss_dt, next_sr_dt, weekday_idx)

    latency_ms = int((datetime.utcnow() - t0).total_seconds() * 1000)

    tithi_name = TITHI_NAMES[tithi_no]
    nak_name = NAKSHATRA_NAMES[naksh - 1]

    return {
        "date": date_str,
        "location": f"{location} ({lat:.4f}, {lon:.4f}, {tz_name})",
        "weekday": WEEKDAY_NAMES[weekday_idx],
        "sunrise": _fmt(sr_jd, tz_name),
        "sunset": _fmt(ss_jd, tz_name),
        "moonrise": _fmt(mr_jd, tz_name),
        "moonset": _fmt(ms_jd, tz_name),
        "tithi": tithi_no,
        "tithi_name": tithi_name,
        "tithi_nature": TITHI_NATURE.get(tithi_name, "Unknown"),
        "paksha": "Shukla" if tithi_no < 15 else "Krishna",
        "nakshatra": naksh,
        "nakshatra_name": nak_name,
        "nakshatra_nature": NAKSHATRA_NATURE.get(nak_name, "Unknown"),
        "yoga": yoga,
        "yoga_name": YOGA_NAMES[yoga - 1],
        "karana": karana,
        "karana_name": KARANA_NAMES[karana - 1],
        "rahu_kaal": rahu,
        "gulika_kaal": gulika,
        "yamaganda": yamaganda,
        "abhijit_muhurta": abhijit,
        "brahma_muhurta": brahma,
        "hora": hora,
        "metadata": {
            "engine": "PySwisseph",
            "ayanamsa": "Lahiri",
            "latency_ms": latency_ms,
        },
    }

# ----------------------------------------------------
# PUBLIC HELPERS
# ----------------------------------------------------

def calculate_tithi(moon_long: float, sun_long: float) -> int:
    return int(((moon_long - sun_long) % 360) // 12)

def calculate_nakshatra(moon_long: float) -> int:
    return int((moon_long % 360) // (360 / 27)) + 1

def calculate_yoga(moon_long: float, sun_long: float) -> int:
    return int(((moon_long + sun_long) % 360) // (360 / 27)) + 1

def calculate_karana(tithi_no: int) -> int:
    return (tithi_no * 2) % 11 + 1

# ----------------------------------------------------
# CORE INTERNALS
# ----------------------------------------------------

def _local_midnight_jd(d: date, tz):
    local_dt = tz.localize(datetime(d.year, d.month, d.day))
    utc_dt = local_dt.astimezone(pytz.utc)
    h = utc_dt.hour + utc_dt.minute/60 + utc_dt.second/3600
    return swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, h)

def _sidereal(jd, body):
    pos, _ = swe.calc_ut(jd, body, EPHE_FLAGS)
    return pos[0] % 360

def _rise_set(jd, body, lat, lon):
    rise_flag = swe.CALC_RISE | swe.BIT_DISC_CENTER
    set_flag = swe.CALC_SET | swe.BIT_DISC_CENTER
    r = _rt(jd, body, rise_flag, lon, lat)
    s = _rt(jd, body, set_flag, lon, lat)
    return r or jd, s or jd

def _rt(jd, body, flag, lon, lat):
    rc, res = swe.rise_trans(jd, body, flag, (lon, lat, 0))
    return res[0] if rc == 0 and res else None

def _jd_to_dt(jd, tz):
    unix = (jd - 2440587.5) * 86400
    return datetime.utcfromtimestamp(unix).replace(tzinfo=pytz.utc).astimezone(tz)

def _fix_day(sr, ss):
    if not sr or not ss:
        return
    if sr >= ss:
        ss = sr + timedelta(hours=12)

def _segment(sr, ss, wd, table):
    if not sr or not ss:
        return {"start": "--:--", "end": "--:--"}
    dur = ss - sr
    slot = table[wd]
    seg = dur / 8
    st = sr + seg * (slot - 1)
    en = st + seg
    return {"start": st.strftime("%H:%M"), "end": en.strftime("%H:%M")}

def _abhijit(sr, ss):
    if not sr or not ss:
        return {"start": "--:--", "end": "--:--"}
    mid = sr + (ss - sr)/2
    return {
        "start": (mid - timedelta(minutes=24)).strftime("%H:%M"),
        "end": (mid + timedelta(minutes=24)).strftime("%H:%M"),
    }

def _brahma(sr):
    if not sr:
        return {"start": "--:--", "end": "--:--"}
    return {
        "start": (sr - timedelta(hours=1, minutes=36)).strftime("%H:%M"),
        "end": (sr - timedelta(minutes=48)).strftime("%H:%M"),
    }

def _horas(sr, ss, next_sr, weekday_idx):
    if not sr or not ss or not next_sr:
        return _empty_horas()
    
    horas = []
    day_seg = (ss - sr) / 12
    night_seg = (next_sr - ss) / 12
    
    # Determine starting planet
    start_planet = WEEKDAY_HORA_START[weekday_idx]
    start_idx = HORA_SEQUENCE.index(start_planet)
    
    cur = sr
    idx = start_idx
    
    # Day Horas
    for _ in range(12):
        st, en = cur, cur + day_seg
        horas.append({"start": st.strftime("%H:%M"), "end": en.strftime("%H:%M"), "planet": HORA_SEQUENCE[idx % 7]})
        cur = en
        idx += 1
        
    # Night Horas
    cur = ss
    for _ in range(12):
        st, en = cur, cur + night_seg
        horas.append({"start": st.strftime("%H:%M"), "end": en.strftime("%H:%M"), "planet": HORA_SEQUENCE[idx % 7]})
        cur = en
        idx += 1
        
    return horas

def _empty_horas():
    return [
        {"start": "--:--", "end": "--:--", "planet": HORA_SEQUENCE[i % 7]}
        for i in range(24)
    ]

def _fmt(jd, tz):
    if jd is None:
        return "--:--"
    return jd_to_time(jd, timezone=tz)

def _resolve_tz(loc, lat, lon):
    if isinstance(loc, dict):
        for k in ("timezone","tz","time_zone"):
            if loc.get(k) in pytz.all_timezones:
                return loc[k]
    tz = _TZ_FINDER.timezone_at(lat=lat, lng=lon)
    return tz if tz in pytz.all_timezones else "Asia/Kolkata"
