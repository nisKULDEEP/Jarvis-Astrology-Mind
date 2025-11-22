# Astro Module Structure

## Overview
The astro module has been reorganized into a proper Python package with modular components for better maintainability and scalability.

## Kundli Matching Engine (New)

The `/v1/match` pipeline now mirrors professional astrologer workflows with a 100-point evaluation system:

- **36 Guna (50%)** – classical Ashtakoota calculated via `astro/matching/match.py`.
- **Navamsa Compatibility (20%)** – D9 chart builder `astro/chart/navamsa.py` + scorer `astro/matching/navamsa_match.py` inspect lagna, 7th lords, Venus/Jupiter strength, and Navamsa Manglik corrections.
- **Dasha Harmony (10%)** – `astro/matching/dasha_compatibility.py` compares running Mahadasha/Antardasha planets with partner lagna lords.
- **Ashtakavarga (10%)** – `astro/matching/ashtakavarga.py` provides 7th house/Venus/Jupiter bindu insights and SAV classifications.
- **Gochara & Timing (5%)** – `astro/matching/transit_check.py` reads current Jupiter/Saturn/Venus transits (Lahiri) for auspicious windows.
- **Rajju + Papasamyam (5%)** – `astro/matching/rajju.py` & `astro/matching/papasamyam.py` guard longevity and malefic balance.

All advanced outputs feed into `astro/matching/full_match.py`, which now publishes a detailed scorecard + Gemini-ready brief via `match_report.py`.

## Directory Structure

```
astro/
├── __init__.py          # Main module exports
├── panchang.py          # Panchang calculations (Tithi, Nakshatra, Sunrise, Sunset)
├── utils.py             # Helper utilities (geocoding, time conversion)
├── charts.py            # Birth chart and divisional chart generation (TODO)
├── dosha.py             # Dosha analysis (Mangal Dosha, Kaal Sarp, etc.) (TODO)
├── yogas.py             # Yoga calculations (TODO)
└── maps.py              # Astrological mapping and analysis (TODO)
```

## Module Breakdown

### 1. `utils.py`
**Purpose**: Common utility functions used across the module

**Functions**:
- `get_lat_lon(location)` - Convert city name or dict to lat/lon coordinates
- `jd_to_time(jd_float, timezone)` - Convert Julian day to human-readable time

### 2. `panchang.py`
**Purpose**: Core Panchang calculations using PySwisseph

**Functions**:
- `get_panchang(date, location)` - Main function to get complete panchang
- `calculate_tithi(moon_longitude, sun_longitude)` - Calculate Tithi from planetary positions
- `calculate_nakshatra(moon_longitude)` - Calculate Nakshatra from Moon position
- `calculate_sunrise_sunset(jd, lon, lat)` - Calculate sunrise/sunset times

### 3. `__init__.py`
**Purpose**: Module initialization and exports

Exports all main functions for easy access:
```python
from astro import get_panchang, calculate_tithi, get_lat_lon
```

### 4. Placeholder Files (for future implementation)
- `charts.py` - Birth charts, D-charts (Navamsa, etc.)
- `dosha.py` - Various dosha analyses
- `yogas.py` - Raj Yoga, Dhana Yoga, etc.
- `maps.py` - Astrological mapping and visualization

## Usage Examples

### Basic Panchang Calculation
```python
from astro import get_panchang

# Using coordinates
result = get_panchang("2025-11-13", {"lat": 28.6139, "lon": 77.2090})

# Using city name
result = get_panchang("2025-11-13", "New Delhi, India")

print(result)
# Output:
# {
#     "date": "2025-11-13",
#     "location": {"lat": 28.6139, "lon": 77.2090},
#     "tithi": "Ekadashi",
#     "nakshatra": "Ashwini",
#     "sunrise": "06:45",
#     "sunset": "17:30",
#     "auspicious": [...]
# }
```

### Individual Calculations
```python
from astro import calculate_tithi, calculate_nakshatra

# Calculate tithi from longitudes
tithi = calculate_tithi(moon_longitude=120.5, sun_longitude=45.2)

# Calculate nakshatra
nakshatra = calculate_nakshatra(moon_longitude=120.5)
```

## API Integration

The module is used in the FastAPI application:

```python
# main.py
from astro import get_panchang

@app.post("/v1/get_panchang")
async def api_get_panchang(body: dict, x_internal_api_key: str = Header(None)):
    data = get_panchang(body["date"], body["location"])
    return data
```

## Benefits of New Structure

1. **Modularity**: Each component has its own file
2. **Maintainability**: Easier to find and update specific functionality
3. **Scalability**: Easy to add new features (charts, doshas, yogas)
4. **Testability**: Can test individual components separately
5. **Clean Imports**: Simple, intuitive import structure

## Migration Notes

- Old `astro.py` renamed to `astro_old.py.bak`
- All functionality preserved and working
- Server automatically reloaded with new structure
- No changes required in `main.py` (imports work the same)

## Next Steps

Future enhancements to implement:

1. **charts.py** - Birth chart generation with all planets
2. **dosha.py** - Mangal Dosha, Kaal Sarp Dosha analysis
3. **yogas.py** - Raj Yoga, Dhana Yoga calculations
4. **maps.py** - Astrological visualization and mapping
5. Add more panchang elements (Karana, Yoga, Rahu Kaal, etc.)
6. Implement Dasha calculations (Vimshottari, etc.)
7. Add house system calculations
