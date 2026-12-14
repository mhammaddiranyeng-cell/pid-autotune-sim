"""Step-response performance metrics for closed-loop evaluation."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class StepMetrics:
    rise_time: float
    overshoot_pct: float
    settling_time: float
    iae: float
    ise: float
    steady_state_error: float


def step_metrics(t, y, setpoint: float, y0: float = 0.0, band: float = 0.02,
                 t_step: float = 0.0) -> StepMetrics:
    t = np.asarray(t, dtype=float)
    y = np.asarray(y, dtype=float)
    span = setpoint - y0
    if span == 0:
        raise ValueError("setpoint must differ from y0")
    dt = float(t[1] - t[0]) if len(t) > 1 else 0.0
    mask = t >= t_step
    ts, ys = t[mask] - t_step, y[mask]
    yn = (ys - y0) / span

    def first(level: float) -> float:
        hits = np.nonzero(yn >= level)[0]
        return float(ts[hits[0]]) if hits.size else math.inf

    rise = first(0.9) - first(0.1)
    overshoot = max(0.0, float(yn.max() - 1.0) * 100.0)
    outside = np.nonzero(np.abs(yn - 1.0) > band)[0]
    if outside.size == 0:
        settling = 0.0
    elif outside[-1] == len(yn) - 1:
        settling = math.inf
    else:
        settling = float(ts[outside[-1] + 1])
    err = setpoint - ys
    iae = float(np.sum(np.abs(err)) * dt)
    ise = float(np.sum(err**2) * dt)
    tail = max(1, len(yn) // 20)
    sse = float(abs(1.0 - np.mean(yn[-tail:])) * abs(span))
    return StepMetrics(rise, overshoot, settling, iae, ise, sse)
