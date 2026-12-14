import pytest

from pid_autotune import Process, relay_autotune
from pid_autotune.relay import RelayError


@pytest.mark.parametrize("gain,tau,theta", [(1.0, 10.0, 2.0), (2.5, 4.0, 1.0), (0.8, 30.0, 6.0)])
def test_relay_matches_analytic_ultimate_point(ultimate, gain, tau, theta):
    p = Process(gain=gain, time_constants=(tau,), dead_time=theta, dt=0.01)
    res = relay_autotune(p)
    ku, pu = ultimate(gain, tau, theta)
    # The describing-function method is an approximation: a few % on Pu, ~15 % on Ku.
    assert res.pu == pytest.approx(pu, rel=0.08)
    assert res.ku == pytest.approx(ku, rel=0.2)
    assert res.cycles_used >= 3


def test_relay_is_robust_to_measurement_noise_with_hysteresis():
    p = Process(gain=1.0, time_constants=(10.0,), dead_time=2.0, dt=0.01)
    clean = relay_autotune(p, hysteresis=0.01)
    for seed in range(3):
        noisy = relay_autotune(p, hysteresis=0.01, noise_std=0.003, seed=seed)
        assert noisy.pu == pytest.approx(clean.pu, rel=0.05)
        assert noisy.ku == pytest.approx(clean.ku, rel=0.1)


def test_hysteresis_lengthens_the_measured_period():
    # With hysteresis the relay identifies a point below the -180° crossing,
    # so the oscillation is slower than the true ultimate period.
    p = Process(gain=1.0, time_constants=(10.0,), dead_time=2.0, dt=0.01)
    assert relay_autotune(p, hysteresis=0.05).pu > relay_autotune(p).pu


def test_relay_leaves_original_process_untouched():
    p = Process(gain=1.0, time_constants=(5.0,), dead_time=1.0)
    relay_autotune(p)
    assert p.output == 0.0


def test_relay_raises_when_too_short():
    p = Process(gain=1.0, time_constants=(50.0,), dead_time=5.0)
    with pytest.raises(RelayError):
        relay_autotune(p, max_time=10.0)


def test_relay_rejects_bad_arguments():
    p = Process()
    with pytest.raises(ValueError):
        relay_autotune(p, relay_amplitude=0)
    with pytest.raises(ValueError):
        relay_autotune(p, hysteresis=-1)
