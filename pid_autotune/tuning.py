"""Tuning rules: ultimate-cycle (from a relay test) and model-based (SIMC)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .identify import FOPDT


@dataclass(frozen=True)
class Gains:
    kp: float
    ki: float
    kd: float
    rule: str

    @property
    def ti(self) -> float:
        return self.kp / self.ki if self.ki else math.inf

    @property
    def td(self) -> float:
        return self.kd / self.kp if self.kp else 0.0


def _from_standard(rule: str, kp: float, ti: float, td: float = 0.0) -> Gains:
    return Gains(kp=kp, ki=kp / ti if ti > 0 else 0.0, kd=kp * td, rule=rule)


# (Kp/Ku, Ti/Pu, Td/Pu)
_ULTIMATE_RULES: dict[str, tuple[float, float, float]] = {
    "zn-pi": (0.45, 1 / 1.2, 0.0),
    "zn-pid": (0.6, 0.5, 0.125),
    "zn-some-overshoot": (1 / 3, 0.5, 1 / 3),
    "zn-no-overshoot": (0.2, 0.5, 1 / 3),
    "tyreus-luyben-pi": (1 / 3.2, 2.2, 0.0),
    "tyreus-luyben-pid": (1 / 2.2, 2.2, 1 / 6.3),
}

ULTIMATE_RULES = tuple(_ULTIMATE_RULES)


def tune_from_relay(ku: float, pu: float, rule: str = "zn-pid") -> Gains:
    if ku <= 0 or pu <= 0:
        raise ValueError("ku and pu must be positive")
    try:
        a, b, c = _ULTIMATE_RULES[rule]
    except KeyError:
        raise ValueError(f"unknown rule {rule!r}; choose from {', '.join(ULTIMATE_RULES)}") from None
    return _from_standard(rule, a * ku, b * pu, c * pu)


def simc(model: FOPDT, tau_c: float | None = None) -> Gains:
    """Skogestad SIMC PI rule for a FOPDT model.

    ``tau_c`` is the desired closed-loop time constant; the default
    ``tau_c = theta`` is Skogestad's recommended robust/fast trade-off.
    """
    if model.tau <= 0:
        raise ValueError("model.tau must be positive")
    theta = max(model.dead_time, 1e-9)
    tau_c = theta if tau_c is None else tau_c
    kc = model.tau / (model.gain * (tau_c + theta))
    ti = min(model.tau, 4.0 * (tau_c + theta))
    return _from_standard("simc-pi", kc, ti)


def fopdt_from_relay(gain: float, ku: float, pu: float) -> FOPDT:
    """Back out an approximate FOPDT model from a relay test plus a known static gain.

    For G = K e^{-θs}/(τs+1): |G(jωu)| = 1/Ku and phase = -π at ωu = 2π/Pu.
    """
    wu = 2 * math.pi / pu
    ratio = abs(gain) * ku
    if ratio <= 1:
        raise ValueError("K*Ku must exceed 1 for a FOPDT fit")
    tau = math.sqrt(ratio**2 - 1) / wu
    theta = (math.pi - math.atan(wu * tau)) / wu
    return FOPDT(gain=gain, tau=tau, dead_time=theta)
