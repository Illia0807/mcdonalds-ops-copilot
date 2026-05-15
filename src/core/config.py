"""
Core configuration for McDonald's Ops Copilot.

Provides base settings, constants, and environment-driven configuration
via Pydantic BaseSettings for dependency-injection-ready usage.
"""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings


class GeneratorSettings(BaseSettings):
    """Telemetry data-generation parameters."""

    # Reproducibility
    random_seed: int = Field(default=42, description="Global RNG seed for full reproducibility")

    # Scope
    store_ids: list[str] = Field(
        default=["IL-001", "IL-002", "IL-003"],
        description="List of store identifiers to simulate",
    )
    simulation_days: int = Field(default=7, description="Number of days of telemetry to generate")
    frequency_minutes: int = Field(default=1, description="Sampling cadence in minutes")

    # Fryer baseline
    fryer_temp_baseline: float = Field(default=175.0, description="Nominal fryer oil temperature (°C)")
    fryer_temp_noise_std: float = Field(default=1.5, description="White-noise σ for fryer temperature")
    fryer_drift_rate_per_hour: float = Field(
        default=0.4, description="Linear drift rate (°C/hour) simulating filter fouling"
    )

    # Freezer baseline
    freezer_temp_baseline: float = Field(default=-18.0, description="Nominal freezer temperature (°C)")
    freezer_cycle_period_minutes: int = Field(
        default=30, description="Compressor defrost-cycle period (minutes)"
    )
    freezer_initial_amplitude: float = Field(
        default=0.5, description="Initial cyclic temperature swing (°C)"
    )
    freezer_amplitude_growth_per_day: float = Field(
        default=0.8, description="Per-day amplitude growth factor (°C) simulating compressor wear"
    )

    # POS baseline
    pos_tx_baseline: float = Field(
        default=45.0, description="Nominal transactions-per-minute rate"
    )
    pos_tx_noise_std: float = Field(default=5.0, description="White-noise σ for POS throughput")
    pos_dropout_probability: float = Field(
        default=0.003, description="Per-minute probability of a connectivity dropout (point anomaly)"
    )

    model_config = {"env_prefix": "OPS_"}


class AppSettings(BaseSettings):
    """Top-level application settings."""

    app_name: str = "McDonald's Ops Copilot"
    version: str = "0.1.0"
    debug: bool = False

    # Имя поля в классе остается таким
    groq_api_key: str = Field(default="", description="API Key for Groq LLM")

    generator: GeneratorSettings = Field(default_factory=GeneratorSettings)

    # ОБНОВЛЕННЫЙ КОНФИГ
    model_config = {
        "env_prefix": "OPS_APP_",
        "env_file": ".env",      # Указываем явно, что нужно читать .env
        "env_file_encoding": "utf-8",
        "extra": "ignore"        # Чтобы не падал, если в .env есть лишние поля
    }


# ---------------------------------------------------------------------------
# Module-level singleton — importable directly, or injected via DI
# ---------------------------------------------------------------------------
settings = AppSettings()
