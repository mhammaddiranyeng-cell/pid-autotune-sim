"""Industrial-style PID: parallel form, derivative on measurement with a
first-order filter, setpoint weighting, output clamping and conditional
integration anti-windup."""

from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class PID:
    kp: float
    ki: float
    kd: float
    dt: float
    out_min: float = -math.inf
    out_max: float = math.inf
    deriv_filter_n: float = 10.0
    setpoint_weight: float = 1.0
    integral: float = field(default=0.0, init=False)
    _prev_pv: float | None = field(default=None, init=False, repr=False)
    _d_filt: float = field(default=0.0, init=False, repr=False)

    def __post_init__(self) -> None:
        if self.dt <= 0:
            raise ValueError("dt must be positive")
        if self.out_min >= self.out_max:
            raise ValueError("out_min must be < out_max")

    def reset(self, integral: float = 0.0) -> None:
        self.integral = integral
        self._prev_pv = None
        self._d_filt = 0.0

    def update(self, setpoint: float, pv: float) -> float:
        error = setpoint - pv
        p = self.kp * (self.setpoint_weight * setpoint - pv)

        # Derivative on measurement avoids "derivative kick" on setpoint steps.
        d_raw = 0.0 if self._prev_pv is None else -(pv - self._prev_pv) / self.dt
        self._prev_pv = pv
        td = self.kd / self.kp if self.kp else 0.0
        tf = td / self.deriv_filter_n if self.deriv_filter_n > 0 else 0.0
        alpha = self.dt / (tf + self.dt)
        self._d_filt += alpha * (d_raw - self._d_filt)
        d = self.kd * self._d_filt

        i_step = self.ki * error * self.dt
        u_unsat = p + self.integral + i_step + d
        u = min(max(u_unsat, self.out_min), self.out_max)

        # Conditional integration: freeze the integrator while saturated,
        # unless the error is pulling the output back into range.
        saturated_high = u_unsat > self.out_max and error > 0
        saturated_low = u_unsat < self.out_min and error < 0
        if not (saturated_high or saturated_low):
            self.integral += i_step
        return u
