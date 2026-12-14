"""Command-line interface: ``python -m pid_autotune --plant heat-exchanger``."""

from __future__ import annotations

import argparse
from pathlib import Path

from .plants import PLANTS, make_plant
from .process import Process
from .report import run_autotune, to_markdown


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="pid_autotune",
        description="Relay-feedback PID autotuning and tuning-rule comparison on a simulated plant.",
    )
    ap.add_argument("--plant", choices=sorted(PLANTS), help="use a preset plant")
    ap.add_argument("--gain", type=float, default=1.0, help="process gain K")
    ap.add_argument("--tau", type=float, nargs="+", default=[10.0], help="lag time constant(s), s")
    ap.add_argument("--dead-time", type=float, default=1.0, help="dead time θ, s")
    ap.add_argument("--dt", type=float, default=0.05, help="sample time, s")
    ap.add_argument("--relay-amp", type=float, default=1.0, help="relay output amplitude d")
    ap.add_argument("--hysteresis", type=float, default=0.0, help="relay hysteresis ε")
    ap.add_argument("--noise", type=float, default=0.0, help="measurement noise std during relay test")
    ap.add_argument("--disturbance", type=float, default=-0.3, help="load disturbance step size")
    ap.add_argument("--max-overshoot", type=float, default=25.0,
                    help="overshoot limit (%%) for the recommended rule")
    ap.add_argument("--out", type=Path, help="write the Markdown report to this file")
    ap.add_argument("--list-plants", action="store_true", help="list preset plants and exit")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.list_plants:
        for name, spec in PLANTS.items():
            print(f"{name:15s} {spec['description']}")
        return 0
    if args.plant:
        process = make_plant(args.plant)
        title = f"PID autotune report: {args.plant}"
    else:
        process = Process(args.gain, tuple(args.tau), args.dead_time, args.dt)
        title = "PID autotune report: custom plant"
    rep = run_autotune(process, relay_amplitude=args.relay_amp, hysteresis=args.hysteresis,
                       noise_std=args.noise, disturbance=args.disturbance,
                       max_overshoot=args.max_overshoot)
    md = to_markdown(rep, title)
    print(md)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8")
        print(f"report written to {args.out}")
    return 0
