"""Preset plants with plausible industrial parameters (time unit: seconds)."""

from __future__ import annotations

from .process import Process

PLANTS: dict[str, dict] = {
    "flow-loop": dict(gain=1.2, time_constants=(1.5,), dead_time=0.4, dt=0.01,
                      description="Liquid flow through a control valve: fast, little dead time"),
    "tank-level": dict(gain=0.9, time_constants=(25.0,), dead_time=2.0, dt=0.05,
                       description="Self-regulating tank level with outlet restriction"),
    "heat-exchanger": dict(gain=1.8, time_constants=(40.0, 8.0), dead_time=6.0, dt=0.1,
                           description="Shell-and-tube outlet temperature vs steam valve"),
    "oven": dict(gain=3.0, time_constants=(120.0, 30.0, 10.0), dead_time=15.0, dt=0.5,
                 description="Electric curing oven: slow third-order thermal process"),
}


def make_plant(name: str) -> Process:
    try:
        spec = dict(PLANTS[name])
    except KeyError:
        raise ValueError(f"unknown plant {name!r}; choose from {', '.join(PLANTS)}") from None
    spec.pop("description")
    return Process(**spec)
