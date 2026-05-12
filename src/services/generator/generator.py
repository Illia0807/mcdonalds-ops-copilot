from __future__ import annotations
from datetime import datetime, timezone
import numpy as np
import polars as pl
import pandas as pd

from src.api.schemas import DeviceType
from src.core.config import GeneratorSettings
from .kb import HEBREW_KB
from .signals import FryerSignalBuilder, FreezerSignalBuilder, POSSignalBuilder

class TelemetryGenerator:
    """
    Generator orchestrator. Collects signals from different builders
    into a single Polars DataFrame.
    """

    def __init__(self, cfg: GeneratorSettings | None = None) -> None:
        from src.core.config import settings
        self._cfg = cfg or settings.generator

    def generate(self) -> pl.DataFrame:
        timestamps = self._timestamps()
        frames = []

        for store_id in self._cfg.store_ids:
            store_seed = self._cfg.random_seed + hash(store_id) % (2**31)
            rng = np.random.default_rng(store_seed)

            # Collect data for each device
            frames.append(self._build_frame(timestamps, store_id, DeviceType.FRYER, FryerSignalBuilder, "oil_temperature", "°C", rng))
            frames.append(self._build_frame(timestamps, store_id, DeviceType.FREEZER, FreezerSignalBuilder, "cabinet_temperature", "°C", rng))
            frames.append(self._build_frame(timestamps, store_id, DeviceType.POS, POSSignalBuilder, "transactions_per_minute", "tx/min", rng))

        return (
            pl.concat(frames)
            .sort(["store_id", "device_type", "timestamp"])
            .with_columns(pl.col("value").round(3))
        )

    def _build_frame(self, timestamps, store_id, device_type, builder_class, signal_name, unit, rng):
        """Universal method for building a device frame."""
        n = len(timestamps)
        values = builder_class(n, rng, self._cfg).build()
        return pl.DataFrame({
            "timestamp": timestamps,
            "store_id": [store_id] * n,
            "device_type": [device_type.value] * n,
            "signal_name": [signal_name] * n,
            "value": values,
            "unit": [unit] * n,
        })

    def _timestamps(self) -> list[datetime]:
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        periods = self._cfg.simulation_days * 24 * 60
        return pd.date_range(start, periods=periods, freq="1min", tz="UTC").to_pydatetime().tolist()

    @property
    def hebrew_kb(self) -> dict[str, str]:
        return HEBREW_KB