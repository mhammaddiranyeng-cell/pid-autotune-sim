import math

import numpy as np
import pytest

from pid_autotune import FOPDT, Process, identify_fopdt, simc, tune_from_relay
from pid_autotune.report import step_test
from pid_autotune.tuning import ULTIMATE_RULES, fopdt_from_relay


def test_identify_recovers_fopdt():
    p = Process(gain=2.0, time_constants=(8.0,), dead_time=3.0, dt=0.01)
    t, y = step_test(p, du=1.0)
    m = identify_fopdt(t, y, du=1.0)
    assert m.gain == pytest.approx(2.0, rel=1e-3)
    assert m.tau == pytest.approx(8.0, rel=0.02)
    assert m.dead_time == pytest.approx(3.0, abs=0.05)


def test_identify_negative_gain_and_step_size():
    p = Process(gain=-1.5, time_constants=(4.0,), dead_time=1.0, dt=0.01)
    t, y = step_test(p, du=2.0)
    m = identify_fopdt(t, y, du=2.0)
    assert m.gain == pytest.approx(-1.5, rel=1e-3)
    assert m.tau == pytest.approx(4.0, rel=0.03)


def test_identify_errors():
    t = np.linspace(0, 10, 100)
    with pytest.raises(ValueError):
        identify_fopdt(t, np.zeros(100), du=1.0)
    with pytest.raises(ValueError):
        identify_fopdt(t, t, du=0.0)


def test_ziegler_nichols_pid_formula():
    g = tune_from_relay(ku=10.0, pu=4.0, rule="zn-pid")
    assert g.kp == pytest.approx(6.0)
    assert g.ti == pytest.approx(2.0)
    assert g.td == pytest.approx(0.5)


def test_tyreus_luyben_is_more_conservative_than_zn():
    zn = tune_from_relay(5.0, 10.0, "zn-pi")
    tl = tune_from_relay(5.0, 10.0, "tyreus-luyben-pi")
    assert tl.kp < zn.kp and tl.ti > zn.ti


@pytest.mark.parametrize("rule", ULTIMATE_RULES)
def test_all_rules_give_positive_gains(rule):
    g = tune_from_relay(3.0, 7.0, rule)
    assert g.kp > 0 and g.ki > 0 and g.kd >= 0 and g.rule == rule


def test_unknown_rule_and_bad_inputs():
    with pytest.raises(ValueError, match="unknown rule"):
        tune_from_relay(1, 1, "magic")
    with pytest.raises(ValueError):
        tune_from_relay(0, 1)


def test_simc_formula():
    g = simc(FOPDT(gain=2.0, tau=10.0, dead_time=1.0))
    assert g.kp == pytest.approx(10.0 / (2.0 * 2.0))
    assert g.ti == pytest.approx(8.0)  # min(tau, 4*(tau_c+theta)) = min(10, 8)
    assert g.kd == 0.0


def test_fopdt_from_relay_roundtrip(ultimate):
    ku, pu = ultimate(1.5, 12.0, 3.0)
    m = fopdt_from_relay(1.5, ku, pu)
    assert m.tau == pytest.approx(12.0, rel=1e-6)
    assert m.dead_time == pytest.approx(3.0, rel=1e-6)
    with pytest.raises(ValueError):
        fopdt_from_relay(0.1, 1.0, 5.0)
    assert tune_from_relay(1, 1, "zn-pi").td == 0.0
