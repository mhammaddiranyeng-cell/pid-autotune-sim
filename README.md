# pid-autotune-sim

[![CI](https://github.com/mhammaddiranyeng-cell/pid-autotune-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/mhammaddiranyeng-cell/pid-autotune-sim/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![Deps](https://img.shields.io/badge/deps-numpy%20only-green)

**Relay-feedback PID autotuning, and an honest comparison of tuning rules, on simulated industrial processes.**
No PLC, no plant, no API keys: just `numpy`.

## The problem

Most PID loops in real plants (temperature, flow, level, pressure) are still tuned by hand or left on
factory defaults. Commissioning engineers usually reach for Ziegler–Nichols, but which rule actually
suits *this* process? How much overshoot will it cause, and how fast will it reject a load disturbance?
Trying that on a live heat exchanger is slow and risky.

`pid-autotune-sim` reproduces the workflow you would use on a PLC/DCS, in software:

1. **Relay test** (Åström–Hägglund). Swap the controller for an on/off relay, let the loop settle into a
   limit cycle, and read off the ultimate gain **Ku** and period **Pu**. This is the same method behind
   the "autotune" button on many industrial controllers.
2. **Open-loop step test.** Fit a FOPDT model (gain, time constant, dead time) with the Smith two-point method.
3. **Tune.** Apply Ziegler–Nichols (PI, PID, some/no overshoot), Tyreus–Luyben (PI, PID) and Skogestad SIMC.
4. **Evaluate.** Simulate each candidate in closed loop (a setpoint step, then a load disturbance) and score
   overshoot, rise and settling time, IAE/ISE, disturbance peak and recovery.
5. **Recommend** the rule with the lowest total IAE among those that settled within an overshoot limit,
   and write a Markdown report.

## How it works

```
           ┌──────────── relay test ─────────────┐
           │   u = ±d  ──►  plant  ──►  y         │──► Ku = 4d / (π·√(a²−ε²)),  Pu
           └──────────────────────────────────────┘
           ┌──────────── step test ──────────────┐
           │   Δu  ──►  plant  ──►  y(t)          │──► FOPDT  K, τ, θ  (28.3 % / 63.2 % points)
           └──────────────────────────────────────┘
                              │
              ZN · Tyreus–Luyben · SIMC tuning rules
                              │
   ┌──────── closed loop (per rule) ────────┐
   │  SP ─►(Σ)─► PID ─► [sat] ─►(Σ)─► plant ─┬─► PV
   │        ▲-                   ▲ load d     │
   │        └────────────────────┴────────────┘
   └────────────────────────────────────────┘
                              │
        metrics ► ranking ► Markdown report + ASCII trend
```

| Module | What it does |
|---|---|
| `process.py` | Gain + N cascaded first-order lags + dead-time buffer, with exact ZOH discretisation (unconditionally stable) |
| `pid.py` | Industrial PID: parallel form, derivative-on-measurement with a filter (no derivative kick), setpoint weighting, output clamping, conditional-integration anti-windup |
| `relay.py` | Relay experiment with hysteresis and measurement noise; cycles are timed on relay switches, so noise can't fake extra cycles |
| `identify.py` | Smith two-point FOPDT identification, which also handles negative (reverse-acting) gains |
| `tuning.py` | Six ultimate-cycle rules, SIMC PI, and FOPDT reconstruction from (K, Ku, Pu) |
| `metrics.py` | Rise time, % overshoot, 2 % settling time, IAE, ISE, steady-state error |
| `plants.py` | Presets: `flow-loop`, `tank-level`, `heat-exchanger` (2nd order) and `oven` (3rd order) |

## Example output

`python -m pid_autotune --plant heat-exchanger` (K = 1.8, τ = 40 s + 8 s, θ = 6 s):

| Rule | Kp | Ti (s) | Td (s) | Overshoot % | Rise (s) | Settle 2% (s) | IAE sp | Dist. peak | IAE dist | Settled |
|---|---|---|---|---|---|---|---|---|---|---|
| zn-pid | 2.861 | 21.90 | 5.48 | 52.6 | 9.70 | 81.9 | 26.92 | 0.098 | 2.61 | yes |
| **tyreus-luyben-pid** ⭐ | 2.167 | 96.36 | 6.95 | 0.0 | 18.50 | 138.2 | 24.36 | 0.114 | 12.98 | yes |
| zn-pi | 2.146 | 36.50 | 0.00 | 50.9 | 12.30 | 178.4 | 37.14 | 0.143 | 5.59 | yes |
| zn-some-overshoot | 1.589 | 21.90 | 14.60 | 29.0 | 19.30 | 183.1 | 37.25 | 0.103 | 5.83 | yes |
| simc-pi | 0.856 | 41.38 | 0.00 | 4.9 | 31.20 | 91.9 | 29.87 | 0.206 | 14.49 | yes |
| zn-no-overshoot | 0.954 | 21.90 | 14.60 | 26.8 | 28.00 | 216.0 | 44.67 | 0.144 | 9.95 | yes |
| tyreus-luyben-pi | 1.490 | 96.36 | 0.00 | 4.2 | 20.40 | 271.2 | 35.28 | 0.181 | 19.42 | yes |

⭐ is the recommendation: lowest total IAE among rules that settled with overshoot ≤ 25 %.
Full reports for every preset are in [`examples/`](examples/).

**Things the simulator makes obvious:**
- Classic **ZN-PID** gives the best disturbance rejection, but at more than 50 % setpoint overshoot.
- **Tyreus–Luyben** is far gentler on setpoint changes, but much slower to reject loads.
- A rule's name is not a promise: on the lag-dominant `tank-level` preset, "ZN no-overshoot"
  still overshoots by about 47 %, because its short integral time dominates.
- On higher-order plants (`oven`) the FOPDT fit inflates the apparent dead time, and SIMC becomes conservative.

## Quick start

```bash
git clone https://github.com/mhammaddiranyeng-cell/pid-autotune-sim
cd pid-autotune-sim
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m pid_autotune --list-plants
python -m pid_autotune --plant heat-exchanger --out reports/hx.md

# your own process: K=2, two lags (30 s, 5 s), 4 s dead time, a noisy relay test with hysteresis
python -m pid_autotune --gain 2 --tau 30 5 --dead-time 4 --dt 0.1 \
    --noise 0.002 --hysteresis 0.01 --max-overshoot 10

pytest -q
```

As a library:

```python
from pid_autotune import Process, relay_autotune, tune_from_relay, simulate_closed_loop, step_metrics

plant = Process(gain=1.8, time_constants=(40, 8), dead_time=6, dt=0.1)
relay = relay_autotune(plant, relay_amplitude=1.0, hysteresis=0.01)
gains = tune_from_relay(relay.ku, relay.pu, "tyreus-luyben-pid")
sim = simulate_closed_loop(plant, gains, setpoint=1.0, out_min=0, out_max=2)
print(gains, step_metrics(sim.t, sim.y, 1.0))
```

## Why it matters on real hardware

The PID class uses the same structure you would put in a Delta/Siemens PLC function block or on an ESP32:
derivative on PV, a filtered D term, anti-windup on a saturated valve, and setpoint weighting.
Gains tuned here transfer directly (watch the units: Ti and Td are in seconds, and the output is in % of the actuator range).
A natural next step is to run `relay_autotune` against a live loop over Modbus RTU/MQTT
instead of the simulated `Process`.

## Tests

51 pytest tests cover the following. The relay test is checked against the **analytic** ultimate point of a FOPDT
plant (solved from `atan(ωτ) + ωθ = π`); identification recovers known models; the rule formulas, the anti-windup
and no-derivative-kick behaviour, the step metrics against closed-form first-order values, the noise robustness, and
the CLI all have tests. CI runs on every push (GitHub Actions, Python 3.12).

## Tech

Python 3.12 · NumPy · pytest · GitHub Actions. Control theory: relay feedback / describing function, Ziegler–Nichols,
Tyreus–Luyben, Skogestad SIMC, FOPDT identification.

## License

MIT
