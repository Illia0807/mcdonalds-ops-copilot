import warnings
import logging
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from src.api.schemas import AnomalyEvent, DeviceType, Severity
from src.services.analyzer.config import DetectorSettings

logger = logging.getLogger(__name__)

def _run_stl(series: pd.Series, cfg: DetectorSettings):
    from statsmodels.tsa.seasonal import STL
    if len(series) < 2 * cfg.stl_period:
        raise ValueError(f"Series too short for STL")
    
    result = STL(series, period=cfg.stl_period, robust=cfg.stl_robust).fit()
    return (
        pd.Series(result.trend, index=series.index),
        pd.Series(result.seasonal, index=series.index),
        pd.Series(result.resid, index=series.index)
    )

def _classify_severity(score: float, cfg: DetectorSettings, device: DeviceType) -> Severity:
    # ... скопируй сюда логику из своего detector.py ...
    if device == DeviceType.FRYER:
        return Severity.HIGH if score >= cfg.fryer_drift_high_c_per_hour else Severity.LOW
    # и так далее для всех типов
    return Severity.LOW

def _build_context_summary(device, anomaly_type, severity, start, end, peak_score, signal_name, store_id):
    # ... скопируй сюда формирование строки из своего detector.py ...
    duration_min = int((end - start).total_seconds() / 60)
    return f"[{severity.value}] Anomaly in {store_id} ({duration_min} min)"

def _merge_flagged_indices(
    timestamps: pd.DatetimeIndex,
    mask: np.ndarray,
    scores: np.ndarray,
    cfg: DetectorSettings,
    device: DeviceType,
    store_id: str,
    signal_name: str,
    anomaly_type: str,
) -> list[AnomalyEvent]:
    """
    Объединяет отдельные точки аномалий в непрерывные временные окна.
    """
    flagged_idx = np.where(mask)[0]
    if flagged_idx.size == 0:
        return []

    gap = cfg.merge_gap_minutes
    min_dur = cfg.min_event_duration_minutes

    # Собираем группы (runs)
    runs: list[tuple[int, int, float]] = []
    run_start = flagged_idx[0]
    run_end = flagged_idx[0]
    run_peak = scores[flagged_idx[0]]

    for idx in flagged_idx[1:]:
        if idx - run_end <= gap:
            run_end = idx
            run_peak = max(run_peak, scores[idx])
        else:
            runs.append((run_start, run_end, run_peak))
            run_start = idx
            run_end = idx
            run_peak = scores[idx]
    runs.append((run_start, run_end, run_peak))

    # Создаем объекты событий
    events: list[AnomalyEvent] = []
    for start_idx, end_idx, peak_score in runs:
        duration = end_idx - start_idx + 1
        
        # Если событие слишком короткое — пропускаем
        if duration < min_dur:
            continue

        # Преобразуем индексы в реальное время
        start_ts = timestamps[start_idx].to_pydatetime().replace(tzinfo=timezone.utc)
        end_ts = timestamps[end_idx].to_pydatetime().replace(tzinfo=timezone.utc)
        
        severity = _classify_severity(peak_score, cfg, device)
        summary = _build_context_summary(
            device, anomaly_type, severity, start_ts, end_ts, peak_score, signal_name, store_id
        )

        events.append(
            AnomalyEvent(
                store_id=store_id,
                device_type=device,
                start_ts=start_ts,
                end_ts=end_ts,
                severity=severity,
                anomaly_type=anomaly_type,
                context_summary=summary,
            )
        )

    return events