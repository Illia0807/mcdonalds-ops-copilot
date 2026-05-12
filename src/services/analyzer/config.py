"""
Typed configuration for the anomaly detection engine.

Kept separate from ``src/core/config.py`` so that detector settings can be
tuned independently of generator settings, and injected via DI without
coupling the two subsystems.
"""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings


class DetectorSettings(BaseSettings):
    """
    Thresholds and hyper-parameters for ``HybridAnomalyDetector``.

    All values are overridable via environment variables prefixed ``OPS_DET_``.
    """

    # ── STL decomposition ────────────────────────────────────────────────────
    stl_period: int = Field(
        default=1440,
        description=(
            "Seasonal period in samples.  1440 = 1 day at 1-minute resolution. "
            "Passed directly to ``STL(period=...)``.  Must be ≥ 2."
        ),
    )
    stl_robust: bool = Field(
        default=True,
        description="Use robust STL (LOESS with bisquare weights) to limit outlier leverage.",
    )
    stl_seasonal: int = Field(
        default=7,
        description="Length of the seasonal LOESS window (must be odd, ≥ 7).",
    )
    stl_trend: int | None = Field(
        default=None,
        description=(
            "Length of the trend LOESS window.  None lets statsmodels choose the "
            "smallest odd number ≥ ⌈1.5·period / (1 − 1.5/seasonal)⌉."
        ),
    )

    # ── Rolling statistics window ─────────────────────────────────────────────
    rolling_window_minutes: int = Field(
        default=120,
        description="Window size (samples) for rolling MAD / variance calculations.",
    )

    # ── Modified Z-score thresholds (MAD-based) ───────────────────────────────
    # |modified_z| > threshold  →  classified as that severity level
    zscore_low: float = Field(default=2.5, description="Modified Z-score threshold for LOW anomaly.")
    zscore_medium: float = Field(default=3.5, description="Modified Z-score threshold for MEDIUM anomaly.")
    zscore_high: float = Field(default=5.0, description="Modified Z-score threshold for HIGH anomaly.")

    # ── Fryer drift detector ──────────────────────────────────────────────────
    fryer_drift_window_hours: float = Field(
        default=2.0,
        description=(
            "Rolling window (hours) used to measure the trend slope for the "
            "fryer linear-drift detector."
        ),
    )
    fryer_drift_low_c_per_hour: float = Field(
        default=0.25,
        description="Trend slope (°C/h) above which a LOW fryer drift alert fires.",
    )
    fryer_drift_medium_c_per_hour: float = Field(
        default=0.50,
        description="Trend slope (°C/h) above which a MEDIUM fryer drift alert fires.",
    )
    fryer_drift_high_c_per_hour: float = Field(
        default=0.80,
        description="Trend slope (°C/h) above which a HIGH fryer drift alert fires.",
    )

    # ── Freezer variance detector ─────────────────────────────────────────────
    freezer_variance_window_minutes: int = Field(
        default=60,
        description="Window (samples) for rolling std-dev of residuals in the freezer detector.",
    )
    # Снижаем пороги в 3-5 раз
    freezer_var_low_sigma: float = Field(
        default=0.3,  # Было 1.5
        description="Rolling residual std-dev threshold for LOW freezer instability.",
    )
    freezer_var_medium_sigma: float = Field(
        default=0.8,  # Было 2.5
        description="Rolling residual std-dev threshold for MEDIUM freezer instability.",
    )
    freezer_var_high_sigma: float = Field(
        default=1.0,  # Было 4.0
        description="Rolling residual std-dev threshold for HIGH freezer instability.",
    )

    # ── Event merging ─────────────────────────────────────────────────────────
    merge_gap_minutes: int = Field(
        default=5,
        description=(
            "Maximum gap between consecutive flagged samples (in minutes) that will "
            "be merged into a single AnomalyEvent.  Prevents alert storms."
        ),
    )
    min_event_duration_minutes: int = Field(
        default=2,
        description="Discard events shorter than this many minutes (noise suppression).",
    )

    model_config = {"env_prefix": "OPS_DET_"}


# Module-level singleton
detector_settings = DetectorSettings()
