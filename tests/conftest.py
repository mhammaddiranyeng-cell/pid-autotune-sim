import math

import pytest


def analytic_ultimate(gain: float, tau: float, theta: float) -> tuple[float, float]:
    """Exact Ku, Pu of a FOPDT plant: solve atan(w*tau) + w*theta = pi by bisection."""
    lo, hi = 1e-6, math.pi / theta
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.atan(mid * tau) + mid * theta < math.pi:
            lo = mid
        else:
            hi = mid
    w = (lo + hi) / 2
    return math.sqrt(1 + (w * tau) ** 2) / gain, 2 * math.pi / w


@pytest.fixture
def ultimate():
    return analytic_ultimate
