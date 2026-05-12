import numpy as np
import pandas as pd
from src.services.analyzer.config import DetectorSettings

class FreezerVarianceDetector:
    """Detects growing oscillation amplitude (compressor wear)."""
    def detect(
        self,
        raw: pd.Series,
        trend: pd.Series | None,
        seasonal: pd.Series | None,
        resid: pd.Series | None,
        cfg: DetectorSettings,
    ) -> tuple[np.ndarray, np.ndarray]:
        
        # LOGIC: Instead of residuals (resid), which STL has cleaned,
        # we look at (raw - trend). This captures all the "noise" in temperature.
        if trend is None:
            signal_to_check = raw
        else:
            signal_to_check = raw - trend

        window = max(cfg.freezer_variance_window_minutes, 10)
        
        # We calculate the moving standard deviation (how much the signal fluctuates)
        rolling_std = signal_to_check.rolling(window=window, min_periods=window // 2).std()
        scores = rolling_std.to_numpy(dtype=np.float64, na_value=0.0)
        
        # We use our new low thresholds from the config
        mask = scores > cfg.freezer_var_low_sigma
        return mask, scores