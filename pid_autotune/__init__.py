"""pid-autotune-sim: relay-feedback PID autotuning on simulated industrial processes."""

from .identify import FOPDT, identify_fopdt
from .loop import SimResult, simulate_closed_loop
from .metrics import StepMetrics, step_metrics
from .pid import PID
from .process import Process
from .relay import RelayResult, relay_autotune
from .tuning import Gains, simc, tune_from_relay

__all__ = [
    "FOPDT",
    "Gains",
    "PID",
    "Process",
    "RelayResult",
    "SimResult",
    "StepMetrics",
    "identify_fopdt",
    "relay_autotune",
    "simc",
    "simulate_closed_loop",
    "step_metrics",
    "tune_from_relay",
]

__version__ = "0.1.0"
