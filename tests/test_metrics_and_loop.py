import math

import numpy as np
import pytest

from pid_autotune import Gains, Process, simulate_closed_loop, step_metrics


def test_first_order_step_metrics():
    tau = 2.0
    t = np.arange(0, 40, 0.001)
    y = 1 - np.exp(-t / tau)
    m = step_metrics(t, y, setpoint=1.0)
    assert m.overshoot_pct == 0.0
    assert m.rise_time == pytest.approx(tau * math.log(9), rel=1e-3)
    assert m.settling_time == pytest.approx(tau * math.log(50), rel=1e-3)
    assert m.iae == pytest.approx(tau, rel=1e-2)
    assert m.steady_state_error < 1e-6


def test_overshoot_and_unsettled():
    t = np.linspace(0, 10, 1001)
    y = 1 - np.exp(-0.5 * t) * np.cos(3 * t)
    assert step_metrics(t, y, 1.0).overshoot_pct > 30
    m = step_metrics(t, np.full_like(t, 0.5), 1.0)
    assert math.isinf(m.settling_time) and math.isinf(m.rise_time)
    with pytest.raises(ValueError):
        step_metrics(t, y, setpoint=0.0)


def test_closed_loop_tracks_setpoint_and_rejects_disturbance():
    p = Process(gain=1.0, time_constants=(10.0,), dead_time=1.0, dt=0.05)
    g = Gains(kp=3.0, ki=0.3, kd=0.0, rule="manual")
    r = simulate_closed_loop(p, g, setpoint=2.0, duration=200, disturbance_time=100,
                             disturbance=-0.5)
    assert r.y[int(95 / 0.05)] == pytest.approx(2.0, abs=0.01)
    assert r.y[int(102 / 0.05)] < 2.0  # disturbance pulls PV down...
    assert r.y[-1] == pytest.approx(2.0, abs=0.01)  # ...integral action recovers


def test_closed_loop_respects_output_limits():
    p = Process(gain=1.0, time_constants=(5.0,), dead_time=0.5)
    g = Gains(kp=20.0, ki=5.0, kd=0.0, rule="hot")
    r = simulate_closed_loop(p, g, setpoint=1.0, duration=60, out_min=0.0, out_max=1.5)
    assert r.u.max() <= 1.5 and r.u.min() >= 0.0
