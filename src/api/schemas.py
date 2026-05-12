"""
Pydantic v2 data contracts for McDonald's Ops Copilot.

All public-facing DTOs live here so that API, services, and the generator
share a single source of truth for validation and serialisation.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------


class DeviceType(str, Enum):
    """Physical device categories present in a McDonald's outlet."""

    FRYER = "FRYER"
    FREEZER = "FREEZER"
    POS = "POS"
    HVAC = "HVAC"


class Severity(str, Enum):
    """Operational alert severity levels."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


# ---------------------------------------------------------------------------
# Telemetry
# ---------------------------------------------------------------------------


class TelemetryRecord(BaseModel):
    """
    A single sensor reading from a store device.

    Attributes
    ----------
    timestamp:    UTC moment of the measurement.
    store_id:     Unique store identifier (e.g. ``"IL-001"``).
    device_type:  Category of the emitting device.
    signal_name:  Human-readable signal label (e.g. ``"oil_temperature"``).
    value:        Numeric measurement value.
    unit:         SI or domain unit string (e.g. ``"°C"``, ``"tx/min"``).
    """

    timestamp: datetime
    store_id: str = Field(..., min_length=1, max_length=32)
    device_type: DeviceType
    signal_name: str = Field(..., min_length=1, max_length=64)
    value: float
    unit: str = Field(..., min_length=1, max_length=16)

    model_config = {"frozen": True}


# ---------------------------------------------------------------------------
# Anomaly Events
# ---------------------------------------------------------------------------


class AnomalyEvent(BaseModel):
    """
    A detected anomaly window on a specific device signal.

    Attributes
    ----------
    id:              Auto-generated UUID for deduplication.
    store_id:        Originating store.
    device_type:     Affected device category.
    start_ts:        Inclusive anomaly window start (UTC).
    end_ts:          Inclusive anomaly window end (UTC).
    severity:        Assessed operational impact.
    anomaly_type:    Machine-readable anomaly label (e.g. ``"LINEAR_DRIFT"``).
    context_summary: Free-text summary for LLM context injection.
    """

    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    store_id: str = Field(..., min_length=1, max_length=32)
    device_type: DeviceType
    start_ts: datetime
    end_ts: datetime
    severity: Severity
    anomaly_type: str = Field(..., min_length=1, max_length=64)
    context_summary: str = Field(..., min_length=1)

    @field_validator("end_ts")
    @classmethod
    def end_must_be_after_start(cls, v: datetime, info: Any) -> datetime:
        start = info.data.get("start_ts")
        if start is not None and v < start:
            raise ValueError("end_ts must be >= start_ts")
        return v

    model_config = {"frozen": True}


# ---------------------------------------------------------------------------
# Alert Payload (LLM-generated, Hebrew-first)
# ---------------------------------------------------------------------------


class AlertPayload(BaseModel):
    """
    Structured alert ready for delivery to store operations staff.

    All user-facing text fields (``anomaly_summary_he``,
    ``recommended_actions_he``) are in Hebrew to match the locale of
    Israeli McDonald's franchise operations.

    Attributes
    ----------
    alert_id:               Unique identifier, links back to ``AnomalyEvent.id``.
    created_at:             Timestamp when the alert was generated (UTC).
    store_id:               Target store.
    device_type:            Affected device.
    signal_name:            Signal that triggered the alert.
    anomaly_summary_he:     One-paragraph Hebrew summary of the anomaly.
    recommended_actions_he: Ordered list of Hebrew action items for technicians.
    citations:              Knowledge-base chunks used by the LLM (RAG provenance).
    confidence:             Model confidence score [0.0, 1.0].
    """

    alert_id: uuid.UUID
    created_at: datetime = Field(default_factory=datetime.utcnow)
    store_id: str = Field(..., min_length=1, max_length=32)
    device_type: DeviceType
    signal_name: str = Field(..., min_length=1, max_length=64)
    anomaly_summary_he: str = Field(..., min_length=1)
    recommended_actions_he: list[str] = Field(..., min_length=1)
    citations: list[dict[str, Any]] = Field(default_factory=list)
    confidence: float = Field(..., ge=0.0, le=1.0)

    model_config = {"frozen": True}
