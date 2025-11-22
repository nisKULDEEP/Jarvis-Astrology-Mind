"""
Utility functions for astrological calculations.
"""
from datetime import datetime
from geopy.geocoders import Nominatim
import pytz

# Initialize geolocator with longer timeout
geolocator = Nominatim(user_agent="jarvis-astro-engine", timeout=10)


def get_lat_lon(location):
    """
    Convert city name to latitude/longitude, or extract from dict.
    
    Args:
        location: Either a string (city name) or dict with 'lat' and 'lon' keys
        
    Returns:
        tuple: (latitude, longitude)
        
    Raises:
        Exception: If location cannot be resolved
    """
    # If location is already a dict with lat/lon, return them
    if isinstance(location, dict):
        if 'lat' in location and 'lon' in location:
            return location['lat'], location['lon']
        elif 'latitude' in location and 'longitude' in location:
            return location['latitude'], location['longitude']
    
    # If location is a string (city name), geocode it
    if isinstance(location, str):
        try:
            loc = geolocator.geocode(location)
            if loc:
                return loc.latitude, loc.longitude
        except Exception as e:
            raise Exception(f"Unable to resolve location: {e}")
    
    raise Exception("Unable to resolve location - invalid format")


def jd_to_time(jd_float, timezone="Asia/Kolkata"):
    """
    Convert Julian day float to human-readable time string.
    
    Args:
        jd_float: Julian day number
        timezone: Timezone string (default: Asia/Kolkata)
        
    Returns:
        str: Time in HH:MM format
    """
    # Convert Julian float → datetime
    unix_time = (jd_float - 2440587.5) * 86400
    dt_local = datetime.utcfromtimestamp(unix_time).replace(tzinfo=pytz.utc)
    return dt_local.astimezone(pytz.timezone(timezone)).strftime("%H:%M")
