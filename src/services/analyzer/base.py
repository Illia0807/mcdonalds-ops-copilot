from __future__ import annotations
from typing import Protocol, runtime_checkable, Final
import pandas as pd
import numpy as np
from src.services.analyzer.config import DetectorSettings

# Constants that everyone needs
_MAD_SCALE: Final[float] = 1.4826

@runtime_checkable
class BaseDetector(Protocol):
    """""
    Duck-typed interface for anomaly detection strategies.

    Each concrete strategy receives the **full STL result** (trend, seasonal,
    residual components as pandas Series) plus the raw signal, and returns a
    boolean mask — one entry per sample — indicating whether that sample is
    anomalous, alongside a parallel float array of severity scores.

    Using ``Protocol`` rather than ABC allows strategies to be plain dataclasses
    or functions if desired, keeping the interface non-invasive.
    """""
    def detect(
        self,
        raw: pd.Series,
        trend: pd.Series | None,
        seasonal: pd.Series | None,
        resid: pd.Series | None,
        cfg: DetectorSettings,
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Run detection logic on decomposed signal components.

        Parameters
        ----------
        raw:       Original signal values (DatetimeIndex).
        trend:     STL trend component.
        seasonal:  STL seasonal component.
        resid:     STL residual component.
        cfg:       Detector settings (thresholds, window sizes, …).

        Returns
        -------
        anomaly_mask : np.ndarray[bool]
            True where an anomaly is detected.
        severity_scores : np.ndarray[float]
            Continuous score ≥ 0; used to derive LOW / MEDIUM / HIGH after
            thresholding.  The concrete semantics depend on the strategy
            (e.g. modified Z-score, slope in °C/h, rolling σ).
        """
        