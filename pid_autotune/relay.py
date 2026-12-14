"""Åström–Hägglund relay-feedback experiment.

Replacing the controller with an on/off relay makes most processes settle
into a limit cycle at their ultimate (phase -180°) frequency. From the
oscillation period Pu and amplitude a, the describing-function
approximation gives the ultimate gain Ku = 4d / (pi * sqrt(a² - eps²)).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .process import Process


@dataclass
class RelayResult:
    ku: float
    pu: float
    amplitude: float
    cycles_used: int
    t: np.ndarray
    y: np.ndarray
    u: np.ndarray


class RelayError(RuntimeError):
    """Raised when the relay test does not produce a usable limit cycle."""


def relay_autotune(
    process: Process,
    relay_amplitude: float = 1.0,
    hysteresis: float = 0.0,
    max_time: float | None = None,
    cycles: int = 6,
    discard: int = 2,
    noise_std: float = 0.0,
    seed: int | None = 0,
) -> RelayResult:
    """Run a relay test around the process's current operating point (0)."""
    if relay_amplitude <= 0:
        raise ValueError("relay_amplitude must be positive")
    if hysteresis < 0:
        raise ValueError("hysteresis must be >= 0")
    proc = process.copy()
    rng = np.random.default_rng(seed)
    if max_time is None:
        max_time = 60.0 * (sum(proc.time_constants) + proc.dead_time)
    n = int(max_time / proc.dt)

    ts, ys, us = [], [], []
    u = relay_amplitude  # kick the loop
    y = 0.0
    # Cycles are timed by the relay's own -d -> +d switches rather than by raw
    # zero crossings of y: with hysteresis this is immune to measurement noise.
    switches: list[int] = []
    for k in range(n):
        y_meas = y + (rng.normal(0.0, noise_std) if noise_std > 0 else 0.0)
        e = -y_meas  # setpoint = 0 in deviation variables
        prev_u = u
        if e > hysteresis:
            u = relay_amplitude
        elif e < -hysteresis:
            u = -relay_amplitude
        ts.append(k * proc.dt)
        ys.append(y_meas)
        us.append(u)
        if prev_u < 0 < u:
            switches.append(k)
            if len(switches) >= cycles + discard + 1:
                break
        y = proc.step(u)

    t = np.asarray(ts)
    yv = np.asarray(ys)
    uv = np.asarray(us)
    usable = switches[discard:]
    if len(usable) < 3:
        raise RelayError(
            "no sustained oscillation: the process may lack dead time / phase lag, "
            "or max_time is too short"
        )
    periods = np.diff(t[usable])
    pu = float(np.mean(periods))
    start, end = usable[0], usable[-1]
    window = yv[start:end]
    amplitude = float((window.max() - window.min()) / 2.0)
    if amplitude <= hysteresis:
        raise RelayError("oscillation amplitude is not larger than the hysteresis band")
    ku = 4.0 * relay_amplitude / (math.pi * math.sqrt(amplitude**2 - hysteresis**2))
    return RelayResult(ku, pu, amplitude, len(periods), t, yv, uv)
