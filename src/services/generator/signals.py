import numpy as np
import math
from src.core.config import GeneratorSettings

# ---------------------------------------------------------------------------
# Per-device signal generators (pure functions — easy to unit-test)
# ---------------------------------------------------------------------------


class FryerSignalBuilder:
    """
    Builds a Polars Series of fryer oil temperatures exhibiting a
    linear downward drift that mimics progressive filter fouling.

    Parameters
    ----------
    n_minutes:   Total number of 1-minute samples.
    rng:         Seeded NumPy RNG instance for reproducibility.
    cfg:         Generator settings carrying baseline / noise / drift values.
    """

    def __init__(self, n_minutes: int, rng: np.random.Generator, cfg: GeneratorSettings) -> None:
        self._n = n_minutes
        self._rng = rng
        self._cfg = cfg

    def build(self) -> np.ndarray:
        """Return temperature array with linear drift + white noise."""
        t = np.arange(self._n, dtype=np.float64) / 60.0  # hours
        noise = self._rng.normal(0.0, self._cfg.fryer_temp_noise_std, self._n)
        return self._cfg.fryer_temp_baseline - self._cfg.fryer_drift_rate_per_hour * t + noise


class FreezerSignalBuilder:
    """
    Builds a Polars Series of freezer temperatures with cyclic instability.

    The oscillation amplitude grows linearly with elapsed days, modelling
    progressive compressor valve wear.
    """

    def __init__(self, n_minutes: int, rng: np.random.Generator, cfg: GeneratorSettings) -> None:
        self._n = n_minutes
        self._rng = rng
        self._cfg = cfg

    def build(self) -> np.ndarray:
        """Return temperature array with growing-amplitude sinusoidal + noise."""
        t = np.arange(self._n, dtype=np.float64)
        days = t / (60.0 * 24.0)
        amplitude = self._cfg.freezer_initial_amplitude + (
            self._cfg.freezer_amplitude_growth_per_day * days
        )
        period_samples = float(self._cfg.freezer_cycle_period_minutes)
        cycle = amplitude * np.sin(2.0 * math.pi * t / period_samples)
        noise = self._rng.normal(0.0, 0.1, self._n)
        return self._cfg.freezer_temp_baseline + cycle + noise


class POSSignalBuilder:
    """
    Builds a POS transactions-per-minute Series with random connectivity
    dropouts (point anomalies → value = 0).
    """

    def __init__(self, n_minutes: int, rng: np.random.Generator, cfg: GeneratorSettings) -> None:
        self._n = n_minutes
        self._rng = rng
        self._cfg = cfg

    def build(self) -> np.ndarray:
        """Return tx/min array with Bernoulli-sampled zero-value dropouts."""
        base = self._rng.normal(self._cfg.pos_tx_baseline, self._cfg.pos_tx_noise_std, self._n)
        base = np.clip(base, 0.0, None)
        dropout_mask = self._rng.random(self._n) < self._cfg.pos_dropout_probability
        base[dropout_mask] = 0.0
        return base