"""Closed-loop simulation: setpoint step followed by an optional load disturbance."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .pid import PID
from .process import Process
from .tuning import Gains


@dataclass
class SimResult:
    t: np.ndarray
    y: np.ndarray
    u: np.ndarray
    sp: np.ndarray


def simulate_closed_loop(
    process: Process,
    gains: Gains,
    setpoint: float = 1.0,
    duration: float | None = None,
    disturbance_time: float | None = None,
    disturbance: float = 0.0,
    out_min: float = -math.inf,
    out_max: float = math.inf,
    setpoint_weight: float = 1.0,
) -> SimResult:
    proc = process.copy()
    if duration is None:
        duration = 20.0 * (sum(proc.time_constants) + proc.dead_time)
    pid = PID(gains.kp, gains.ki, gains.kd, proc.dt, out_min, out_max,
              setpoint_weight=setpoint_weight)
    n = int(duration / proc.dt)
    t = np.arange(n) * proc.dt
    y = np.zeros(n)
    u = np.zeros(n)
    sp = np.full(n, setpoint)
    pv = proc.output
    for k in range(n):
        y[k] = pv
        u[k] = pid.update(setpoint, pv)
        d = disturbance if disturbance_time is not None and t[k] >= disturbance_time else 0.0
        pv = proc.step(u[k], d)
    return SimResult(t, y, u, sp)
