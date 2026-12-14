import pytest

from pid_autotune import PID


def test_proportional_only():
    c = PID(kp=2.0, ki=0.0, kd=0.0, dt=0.1)
    assert c.update(1.0, 0.25) == pytest.approx(1.5)


def test_integral_accumulates():
    c = PID(kp=0.0, ki=1.0, kd=0.0, dt=0.1)
    for _ in range(10):
        u = c.update(1.0, 0.0)
    assert u == pytest.approx(1.0)


def test_output_clamped_and_antiwindup():
    c = PID(kp=1.0, ki=5.0, kd=0.0, dt=0.1, out_min=0.0, out_max=1.0)
    for _ in range(1000):
        u = c.update(10.0, 0.0)  # saturated high for a long time
    assert u == 1.0
    assert c.integral < 1.5, "integrator must not wind up while saturated"
    # Once the error reverses, the output leaves saturation almost immediately.
    assert c.update(0.0, 0.5) < 1.0


def test_no_derivative_kick_on_setpoint_step():
    c = PID(kp=1.0, ki=0.0, kd=10.0, dt=0.1)
    c.update(0.0, 0.0)
    u = c.update(5.0, 0.0)  # setpoint jumps, measurement unchanged
    assert u == pytest.approx(5.0)


def test_derivative_opposes_rising_measurement():
    c = PID(kp=1.0, ki=0.0, kd=1.0, dt=0.1, deriv_filter_n=1e9)
    c.update(0.0, 0.0)
    assert c.update(0.0, 0.1) < -0.1


def test_setpoint_weight():
    c = PID(kp=2.0, ki=0.0, kd=0.0, dt=0.1, setpoint_weight=0.5)
    assert c.update(1.0, 0.0) == pytest.approx(1.0)


def test_invalid_limits():
    with pytest.raises(ValueError):
        PID(1, 1, 0, 0.1, out_min=1, out_max=0)
    with pytest.raises(ValueError):
        PID(1, 1, 0, 0.0)
