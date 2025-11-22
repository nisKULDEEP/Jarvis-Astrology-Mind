"""
Astro module - Vedic astrology calculations using PySwisseph.

Organized structure:
- core/: Core utilities (utils, maps)
- chart/: Chart generation and analysis
- matching/: Kundli matching functions
- ai/: AI-powered features
"""

# Import main functions for easy access
# Import main functions for easy access
from .panchang.panchang import get_panchang
from .chart.charts import get_chart
from .dasha.dasha import compute_dasha
from .chart.remedies import compute_remedies
from .core import get_lat_lon, jd_to_time, SIGN_MAP, NAK_MAP
from .matching import compute_match, compute_full_match, compute_full_matching
from .ai import generate_marriage_summary

__all__ = [
    'get_panchang',
    'get_chart',
    'compute_dasha',
    'compute_remedies',
    'get_lat_lon',
    'jd_to_time',
    'SIGN_MAP',
    'NAK_MAP',
    'compute_match',
    'compute_full_match',
    'compute_full_matching',
    'generate_marriage_summary',
]
