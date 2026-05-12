import numpy as np
import pandas as pd
from src.services.analyzer.config import DetectorSettings

class FryerDriftDetector:
    """Detects linear temperature drift (filter fouling)."""
    def detect(
        self,
        raw: pd.Series,
        trend: pd.Series | None,
        seasonal: pd.Series | None,
        resid: pd.Series | None,
        cfg: DetectorSettings,
    ) -> tuple[np.ndarray, np.ndarray]:
        if trend is None:
            return np.zeros(len(raw), dtype=bool), np.zeros(len(raw))

        window = max(int(cfg.fryer_drift_window_hours * 60), 10)
        n = len(trend)
        slopes = np.zeros(n, dtype=np.float64)
        trend_vals = trend.to_numpy(dtype=np.float64, na_value=np.nan)
        t = np.arange(window, dtype=np.float64)

        for i in range(window, n):
            segment = trend_vals[i - window : i]
            valid = ~np.isnan(segment)
            if valid.sum() < window // 2:
                slopes[i] = np.nan
                continue
            slope_per_sample = np.polyfit(t[valid], segment[valid], 1)[0]
            slopes[i] = slope_per_sample * 60.0

        abs_slopes = np.abs(slopes)
        mask = abs_slopes > cfg.fryer_drift_low_c_per_hour
        return mask, abs_slopes