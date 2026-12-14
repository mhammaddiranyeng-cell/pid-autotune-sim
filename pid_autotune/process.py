"""Discrete-time process models: gain + cascaded first-order lags + dead time.

A single lag with dead time is the classic FOPDT model used for most
temperature, flow and level loops; two or three lags approximate slower
thermal processes (heat exchangers, ovens, jacketed reactors).
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field


@dataclass
class Process:
    gain: float = 1.0
    time_constants: tuple[float, ...] = (10.0,)
    dead_time: float = 1.0
    dt: float = 0.05
    _states: list[float] = field(init=False, repr=False)
    _delay: deque = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.dt <= 0:
            raise ValueError("dt must be positive")
        if self.dead_time < 0:
            raise ValueError("dead_time must be >= 0")
        if not self.time_constants or any(tc <= 0 for tc in self.time_constants):
            raise ValueError("time_constants must be a non-empty tuple of positive values")
        self.time_constants = tuple(float(tc) for tc in self.time_constants)
        self.reset()

    @property
    def delay_steps(self) -> int:
        return int(round(self.dead_time / self.dt))

    @property
    def output(self) -> float:
        return self._states[-1]

    def reset(self, u0: float = 0.0) -> None:
        """Put the process at steady state for a constant input ``u0``."""
        self._states = [self.gain * u0] * len(self.time_constants)
        self._delay = deque([u0] * self.delay_steps)

    def step(self, u: float, disturbance: float = 0.0) -> float:
        """Advance one sample. ``disturbance`` is a load added to the input."""
        self._delay.append(u + disturbance)
        u_delayed = self._delay.popleft()
        target = self.gain * u_delayed
        for i, tc in enumerate(self.time_constants):
            # Exact zero-order-hold discretisation of each lag: unconditionally stable.
            a = math.exp(-self.dt / tc)
            self._states[i] = a * self._states[i] + (1.0 - a) * target
            target = self._states[i]
        return self._states[-1]

    def copy(self) -> "Process":
        return Process(self.gain, self.time_constants, self.dead_time, self.dt)
