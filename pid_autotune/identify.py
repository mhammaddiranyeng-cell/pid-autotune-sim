"""Open-loop step-test identification of a FOPDT model (Smith two-point method)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class FOPDT:
    gain: float
    tau: float
    dead_time: float


def _crossing_time(t: np.ndarray, y: np.ndarray, level: float) -> float:
    idx = int(np.argmax(y >= level))
    if y[idx] < level:
        raise ValueError("response never reaches the required level; record a longer step test")
    if idx == 0:
        return float(t[0])
    # linear interpolation between samples
    t0, t1, y0, y1 = t[idx - 1], t[idx], y[idx - 1], y[idx]
    return float(t0 + (level - y0) * (t1 - t0) / (y1 - y0))


def identify_fopdt(t, y, du: float, t_step: float = 0.0) -> FOPDT:
    """Fit gain, time constant and dead time to a recorded step response.

    ``y`` must start at its pre-step steady state and settle by the end.
    """
    t = np.asarray(t, dtype=float)
    y = np.asarray(y, dtype=float)
    if du == 0:
        raise ValueError("du must be non-zero")
    y0 = y[0]
    tail = max(1, len(y) // 20)
    dy = float(np.mean(y[-tail:]) - y0)
    if dy == 0:
        raise ValueError("no response to the step")
    yn = (y - y0) / dy  # normalised 0 -> 1 even for negative gains
    t28 = _crossing_time(t, yn, 0.283)
    t63 = _crossing_time(t, yn, 0.632)
    tau = 1.5 * (t63 - t28)
    theta = max(0.0, t63 - tau - t_step)
    return FOPDT(gain=dy / du, tau=tau, dead_time=theta)
