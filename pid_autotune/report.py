"""Autotune pipeline and Markdown report generation."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .identify import FOPDT, identify_fopdt
from .loop import SimResult, simulate_closed_loop
from .metrics import StepMetrics, step_metrics
from .process import Process
from .relay import RelayResult, relay_autotune
from .tuning import ULTIMATE_RULES, Gains, simc, tune_from_relay


@dataclass
class RuleResult:
    gains: Gains
    setpoint: StepMetrics
    dist_peak: float
    dist_iae: float
    settled: bool
    sim: SimResult

    @property
    def score(self) -> float:
        return self.setpoint.iae + self.dist_iae


@dataclass
class AutotuneReport:
    process: Process
    relay: RelayResult
    model: FOPDT
    results: list[RuleResult]
    max_overshoot: float = 25.0

    @property
    def best(self) -> RuleResult:
        """Lowest total IAE among rules that settled within the overshoot limit.

        Falls back to any settled rule, then to all rules, so a pick always exists.
        """
        settled = [r for r in self.results if r.settled]
        ok = [r for r in settled if r.setpoint.overshoot_pct <= self.max_overshoot]
        return min(ok or settled or self.results, key=lambda r: r.score)


def step_test(process: Process, du: float = 1.0, duration: float | None = None):
    proc = process.copy()
    if duration is None:
        duration = 10.0 * (sum(proc.time_constants) + proc.dead_time)
    n = int(duration / proc.dt)
    t = np.arange(n) * proc.dt
    y = np.empty(n)
    for k in range(n):
        y[k] = proc.output
        proc.step(du)
    return t, y


def run_autotune(process: Process, rules=ULTIMATE_RULES, setpoint: float = 1.0,
                 disturbance: float = -0.3, relay_amplitude: float = 1.0,
                 hysteresis: float = 0.0, noise_std: float = 0.0,
                 max_overshoot: float = 25.0) -> AutotuneReport:
    relay = relay_autotune(process, relay_amplitude, hysteresis, noise_std=noise_std)
    t, y = step_test(process)
    model = identify_fopdt(t, y, du=1.0)

    horizon = 12.0 * (sum(process.time_constants) + process.dead_time)
    t_dist = horizon / 2.0
    gain_sets = [tune_from_relay(relay.ku, relay.pu, r) for r in rules] + [simc(model)]
    results = []
    for g in gain_sets:
        sim = simulate_closed_loop(process, g, setpoint, horizon, t_dist, disturbance)
        pre = sim.t < t_dist
        sp_metrics = step_metrics(sim.t[pre], sim.y[pre], setpoint)
        post = ~pre
        dev = np.abs(sim.y[post] - setpoint)
        dist_iae = float(np.sum(dev) * process.dt)
        tail = dev[-max(1, len(dev) // 10):]
        settled = bool(np.all(np.isfinite(sim.y)) and tail.max() < 0.02 * abs(setpoint)
                       and math.isfinite(sp_metrics.settling_time))
        results.append(RuleResult(g, sp_metrics, float(dev.max()), dist_iae, settled, sim))
    return AutotuneReport(process, relay, model, results, max_overshoot)


def ascii_plot(t, y, setpoint: float | None = None, width: int = 64, height: int = 12) -> str:
    t = np.asarray(t, dtype=float)
    y = np.asarray(y, dtype=float)
    idx = np.linspace(0, len(y) - 1, width).astype(int)
    ys = y[idx]
    lo = min(ys.min(), 0.0 if setpoint is None else min(setpoint, 0.0))
    hi = max(ys.max(), setpoint or ys.max())
    if hi == lo:
        hi = lo + 1.0
    grid = [[" "] * width for _ in range(height)]

    def row(v: float) -> int:
        return height - 1 - int(round((v - lo) / (hi - lo) * (height - 1)))

    if setpoint is not None:
        r = row(setpoint)
        for c in range(width):
            grid[r][c] = "-"
    for c, v in enumerate(ys):
        grid[row(v)][c] = "*"
    lines = [f"{hi:8.3f} |" + "".join(grid[0])]
    lines += ["         |" + "".join(g) for g in grid[1:-1]]
    lines.append(f"{lo:8.3f} |" + "".join(grid[-1]))
    lines.append("          " + "-" * width)
    lines.append(f"          t=0{'':{width - 14}}t={t[-1]:.0f}s")
    return "\n".join(lines)


def _fmt(v: float, nd: int = 2) -> str:
    return "∞" if not math.isfinite(v) else f"{v:.{nd}f}"


def to_markdown(rep: AutotuneReport, title: str = "PID autotune report") -> str:
    p, r, m = rep.process, rep.relay, rep.model
    out = [f"# {title}", ""]
    out.append(f"**Plant:** K = {p.gain}, τ = {list(p.time_constants)} s, "
               f"θ = {p.dead_time} s, dt = {p.dt} s")
    out.append("")
    out.append("## 1. Relay feedback test")
    out.append(f"- Ultimate gain **Ku = {r.ku:.3f}**, ultimate period **Pu = {r.pu:.2f} s**")
    out.append(f"- Limit-cycle amplitude a = {r.amplitude:.4f} over {r.cycles_used} cycles")
    out.append("")
    out.append("## 2. Step-test FOPDT identification")
    out.append(f"- K ≈ {m.gain:.3f}, τ ≈ {m.tau:.2f} s, θ ≈ {m.dead_time:.2f} s")
    out.append("")
    out.append("## 3. Tuning rules compared (setpoint step, then load disturbance)")
    out.append("")
    out.append("| Rule | Kp | Ti (s) | Td (s) | Overshoot % | Rise (s) | Settle 2% (s) "
               "| IAE sp | Dist. peak | IAE dist | Settled |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    best = rep.best
    for res in sorted(rep.results, key=lambda x: (not x.settled, x.score)):
        g, s = res.gains, res.setpoint
        name = f"**{g.rule}** ⭐" if res is best else g.rule
        out.append(
            f"| {name} | {g.kp:.3f} | {_fmt(g.ti)} | {_fmt(g.td)} | {s.overshoot_pct:.1f} "
            f"| {_fmt(s.rise_time)} | {_fmt(s.settling_time, 1)} | {s.iae:.2f} "
            f"| {res.dist_peak:.3f} | {res.dist_iae:.2f} | {'yes' if res.settled else 'no'} |"
        )
    out.append("")
    out.append(f"⭐ Recommended: lowest total IAE among rules that settled with overshoot "
               f"≤ {rep.max_overshoot:.0f} %.")
    out.append("")
    out.append(f"## 4. Closed-loop response with `{best.gains.rule}`")
    out.append("")
    out.append("```")
    out.append(ascii_plot(best.sim.t, best.sim.y, best.sim.sp[0]))
    out.append("```")
    out.append("")
    return "\n".join(out)
