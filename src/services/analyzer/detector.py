from __future__ import annotations
import logging
from typing import Final

import polars as pl

from src.api.schemas import AnomalyEvent, DeviceType
from src.services.analyzer.config import DetectorSettings, detector_settings
from src.services.analyzer.base import BaseDetector
from src.services.analyzer.strategies import (
    FryerDriftDetector, 
    FreezerVarianceDetector, 
    POSPointAnomalyDetector
)
from src.services.analyzer.utils import (
    _run_stl, 
    _merge_flagged_indices
)

logger = logging.getLogger(__name__)

# ── Constants ────────────────────────────────────────────────────────────────
_REQUIRED_COLUMNS: Final[frozenset[str]] = frozenset(
    {"timestamp", "store_id", "device_type", "signal_name", "value", "unit"}
)
_MIN_SAMPLES: Final[int] = 100 

# Strategy Registry: Matching a Device Type to Its Detector
_STRATEGY_REGISTRY: dict[DeviceType, tuple[BaseDetector, str]] = {
    DeviceType.FRYER: (FryerDriftDetector(), "LINEAR_DRIFT"),
    DeviceType.FREEZER: (FreezerVarianceDetector(), "CYCLIC_INSTABILITY"),
    DeviceType.POS: (POSPointAnomalyDetector(), "POINT_ANOMALY"),
    DeviceType.HVAC: (FreezerVarianceDetector(), "CYCLIC_INSTABILITY"),
}

class HybridAnomalyDetector:
    """
    Main orchestrator. It doesn't know how to calculate anomalies,
    but it knows who to assign tasks to.
    """

    def __init__(
        self,
        cfg: DetectorSettings | None = None,
        registry: dict[DeviceType, tuple[BaseDetector, str]] | None = None,
    ) -> None:
        self._cfg = cfg or detector_settings
        self._registry = registry or _STRATEGY_REGISTRY

    def analyze(self, df: pl.DataFrame) -> list[AnomalyEvent]:
        """Optimized detection pipeline with DEBUG outputs."""
        meta = self._validate_frame(df)
        store_id, device, signal_name = meta["store_id"], meta["device_type"], meta["signal_name"]

        series = self._to_pandas_series(df)

        if series.std() < 1e-9 or len(series) < _MIN_SAMPLES:
            return []

        # 1. Select strategy from registry
        strategy, anomaly_type = self._registry.get(
            device, (POSPointAnomalyDetector(), "GENERIC_ANOMALY")
        )

        # 2. Lazy evaluation of STL
        trend, seasonal, resid = None, None, None
        if not isinstance(strategy, POSPointAnomalyDetector):
            try:
                trend, seasonal, resid = _run_stl(series, self._cfg)
            except Exception as exc:
                logger.error("STL failed for %s/%s: %s", store_id, signal_name, exc)
                return []

        # 3. Call to the specific algorithm
        try:
            mask, scores = strategy.detect(series, trend, seasonal, resid, self._cfg)
            
            # --- DEBUG CHECK ---
            found_points = mask.sum()
            print(f"DEBUG: Device={device.value} | Anomaly Points detected: {found_points}")
            # -------------------
            
        except Exception as exc:
            logger.error("Strategy detect() failed for %s/%s: %s", store_id, signal_name, exc)
            return []

        # 4. Event aggregation through utilities
        events = _merge_flagged_indices(
            timestamps=series.index,
            mask=mask,
            scores=scores,
            cfg=self._cfg,
            device=device,
            store_id=store_id,
            signal_name=signal_name,
            anomaly_type=anomaly_type,
        )
        
        # --- DEBUG CHECK ---
        print(f"DEBUG: Device={device.value} | Final Events after merge: {len(events)}")
        # -------------------

        return sorted(events, key=lambda e: e.start_ts)

    def analyze_batch(self, df: pl.DataFrame) -> list[AnomalyEvent]:
        """Batch processing of data."""
        all_events: list[AnomalyEvent] = []
        groups = df.group_by(["store_id", "device_type", "signal_name"], maintain_order=True)
        for _, slice_df in groups:
            try:
                all_events.extend(self.analyze(slice_df))
            except Exception as exc:
                logger.error("Batch analyze error: %s", exc)
        return sorted(all_events, key=lambda e: (e.store_id, e.device_type, e.start_ts))

    def _validate_frame(self, df: pl.DataFrame) -> dict:
        # Leave here your validation from the old file (it's small)
        # ... (code _validate_frame)
        return {"store_id": df["store_id"][0], "device_type": DeviceType(df["device_type"][0]), "signal_name": df["signal_name"][0]}

    @staticmethod
    def _to_pandas_series(df: pl.DataFrame):
        # Leave here your conversion to Pandas (it's small)
        # ... (code _to_pandas_series)
        import pandas as pd
        pdf = df.select(["timestamp", "value"]).sort("timestamp").to_pandas()
        pdf["timestamp"] = pd.to_datetime(pdf["timestamp"], utc=True)
        pdf = pdf.set_index("timestamp").sort_index()
        series = pdf["value"].resample("1min").mean().ffill(limit=5)
        series.index = series.index.tz_localize(None)
        return series