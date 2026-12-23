"""Color utility functions for Maya."""
import random
from typing import Tuple


def get_rand_color() -> Tuple[float, float, float]:
    """Generate a random RGB color.
    
    Returns:
        Tuple of (r, g, b) values between 0.0 and 1.0
    """
    return (
        random.uniform(0.0, 1.0),
        random.uniform(0.0, 1.0),
        random.uniform(0.0, 1.0)
    )
