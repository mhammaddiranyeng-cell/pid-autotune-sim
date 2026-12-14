import math

import pytest

from pid_autotune import Process


def test_static_gain_and_dead_time():
    p = Process(gain=2.0, time_constants=(1.0,), dead_time=0.5, dt=0.01)
    ys = [p.step(1.0) for _ in range(2000)]
    # nothing moves during the dead time
    assert all(y == 0.0 for y in ys[:50])
    assert ys[60] > 0.0
    assert ys[-1] == pytest.approx(2.0, rel=1e-6)


def test_first_order_reaches_63_percent_at_tau():
    p = Process(gain=1.0, time_constants=(5.0,), dead_time=0.0, dt=0.01)
    ys = [p.step(1.0) for _ in range(500)]  # t = 5 s
    assert ys[-1] == pytest.approx(1 - math.exp(-1), abs=1e-3)


def test_reset_to_operating_point_and_copy():
    p = Process(gain=3.0, time_constants=(2.0, 1.0), dead_time=0.2)
    p.reset(u0=1.5)
    assert p.output == pytest.approx(4.5)
    assert p.step(1.5) == pytest.approx(4.5)
    q = p.copy()
    assert q.output == 0.0 and q.time_constants == p.time_constants


def test_load_disturbance_adds_to_input():
    p = Process(gain=1.0, time_constants=(0.1,), dead_time=0.0, dt=0.01)
    for _ in range(500):
        y = p.step(1.0, disturbance=-0.4)
    assert y == pytest.approx(0.6, abs=1e-6)


@pytest.mark.parametrize("kwargs", [
    dict(dt=0), dict(dead_time=-1), dict(time_constants=()), dict(time_constants=(0.0,)),
])
def test_invalid_parameters(kwargs):
    with pytest.raises(ValueError):
        Process(**kwargs)
