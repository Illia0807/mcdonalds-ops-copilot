import numpy as np
import pandas as pd
from src.services.analyzer.config import DetectorSettings
from src.services.analyzer.base import _MAD_SCALE

class POSPointAnomalyDetector:
    """Detects sudden zero-throughput point anomalies (connectivity drops)."""
    def detect(
        self,
        raw: pd.Series,
        trend: pd.Series | None = None,
        seasonal: pd.Series | None = None,
        resid: pd.Series | None = None,
        cfg: DetectorSettings = None,
    ) -> tuple[np.ndarray, np.ndarray]:
        values = raw.to_numpy(dtype=np.float64, na_value=np.nan)
        median = np.nanmedian(values)
        mad = np.nanmedian(np.abs(values - median))

        if mad < 1e-10:
            scores = np.where(values <= 0, cfg.zscore_high + 1.0, 0.0)
        else:
            modified_z = _MAD_SCALE * np.abs(values - median) / mad
            direction = np.where(values < median, 1.0, 0.0)
            scores = modified_z * direction

        mask = scores > cfg.zscore_low
        return mask, scores