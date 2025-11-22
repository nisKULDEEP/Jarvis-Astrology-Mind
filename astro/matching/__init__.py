# Kundli matching functions
from .match import compute_match
from .full_match import compute_full_matching

# Backward compatibility alias (older name without trailing 'ing')
def compute_full_match(*args, **kwargs):
	return compute_full_matching(*args, **kwargs)

__all__ = ['compute_match', 'compute_full_match', 'compute_full_matching']
