"""
Unit & integration tests for McDonald's Ops Copilot data layer.

Run with:  pytest tests/ -v
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

import pytest

# ---------------------------------------------------------------------------
# schemas.py tests
# ---------------------------------------------------------------------------


class TestDeviceType:
    def test_all_variants_exist(self):
        from src.api.schemas import DeviceType

        assert {e.value for e in DeviceType} == {"FRYER", "FREEZER", "POS", "HVAC"}

    def test_is_str_enum(self):
        from src.api.schemas import DeviceType

        assert isinstance(DeviceType.FRYER, str)


class TestTelemetryRecord:
    def _make(self, **kwargs):
        from src.api.schemas import DeviceType, TelemetryRecord

        defaults = dict(
            timestamp=datetime(2025, 1, 1, tzinfo=timezone.utc),
            store_id="IL-001",
            device_type=DeviceType.FRYER,
            signal_name="oil_temperature",
            value=175.0,
            unit="°C",
        )
        defaults.update(kwargs)
        return TelemetryRecord(**defaults)

    def test_valid_record(self):
        rec = self._make()
        assert rec.value == 175.0

    def test_frozen(self):
        rec = self._make()
        with pytest.raises(Exception):  # ValidationError or AttributeError
            rec.value = 200.0  # type: ignore[misc]

    def test_store_id_min_length(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            self._make(store_id="")


class TestAnomalyEvent:
    def _make(self, **kwargs):
        from src.api.schemas import AnomalyEvent, DeviceType, Severity

        defaults = dict(
            store_id="IL-001",
            device_type=DeviceType.FREEZER,
            start_ts=datetime(2025, 1, 2, tzinfo=timezone.utc),
            end_ts=datetime(2025, 1, 2, 1, tzinfo=timezone.utc),
            severity=Severity.HIGH,
            anomaly_type="CYCLIC_INSTABILITY",
            context_summary="Growing oscillation detected",
        )
        defaults.update(kwargs)
        return AnomalyEvent(**defaults)

    def test_auto_uuid(self):
        event = self._make()
        assert isinstance(event.id, uuid.UUID)

    def test_two_events_have_distinct_ids(self):
        a, b = self._make(), self._make()
        assert a.id != b.id

    def test_end_before_start_raises(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            self._make(
                start_ts=datetime(2025, 1, 2, 2, tzinfo=timezone.utc),
                end_ts=datetime(2025, 1, 2, 1, tzinfo=timezone.utc),
            )


class TestAlertPayload:
    def _make(self, **kwargs):
        from src.api.schemas import AlertPayload, DeviceType

        defaults = dict(
            alert_id=uuid.uuid4(),
            store_id="IL-002",
            device_type=DeviceType.POS,
            signal_name="transactions_per_minute",
            anomaly_summary_he="זוהתה נפילת קישוריות חריגה",
            recommended_actions_he=["בדוק כבל LAN", "הפעל מחדש את המסוף"],
            citations=[{"source": "KB-5", "score": 0.92}],
            confidence=0.87,
        )
        defaults.update(kwargs)
        return AlertPayload(**defaults)

    def test_valid_payload(self):
        p = self._make()
        assert 0.0 <= p.confidence <= 1.0

    def test_confidence_out_of_range(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            self._make(confidence=1.5)

    def test_empty_actions_list(self):
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            self._make(recommended_actions_he=[])


# ---------------------------------------------------------------------------
# config.py tests
# ---------------------------------------------------------------------------


class TestGeneratorSettings:
    def test_defaults_are_sane(self):
        from src.core.config import GeneratorSettings

        cfg = GeneratorSettings()
        assert cfg.simulation_days == 7
        assert cfg.frequency_minutes == 1
        assert len(cfg.store_ids) == 3

    def test_override_via_kwargs(self):
        from src.core.config import GeneratorSettings

        cfg = GeneratorSettings(simulation_days=3, random_seed=99)
        assert cfg.simulation_days == 3
        assert cfg.random_seed == 99


# ---------------------------------------------------------------------------
# generator.py tests (logic-only — no I/O, no network)
# ---------------------------------------------------------------------------


class TestFryerSignalBuilder:
    def test_length(self):
        import numpy as np
        from src.core.config import GeneratorSettings
        from src.services.generator import FryerSignalBuilder

        cfg = GeneratorSettings(simulation_days=1)
        rng = np.random.default_rng(42)
        n = 24 * 60
        values = FryerSignalBuilder(n, rng, cfg).build()
        assert len(values) == n

    def test_drift_downward(self):
        """Last hour average must be lower than first hour average."""
        import numpy as np
        from src.core.config import GeneratorSettings
        from src.services.generator import FryerSignalBuilder

        cfg = GeneratorSettings(simulation_days=1, fryer_temp_noise_std=0.0)
        rng = np.random.default_rng(0)
        n = 24 * 60
        vals = FryerSignalBuilder(n, rng, cfg).build()
        assert vals[:60].mean() > vals[-60:].mean()


class TestFreezerSignalBuilder:
    def test_length(self):
        import numpy as np
        from src.core.config import GeneratorSettings
        from src.services.generator import FreezerSignalBuilder

        cfg = GeneratorSettings(simulation_days=2)
        rng = np.random.default_rng(1)
        n = 2 * 24 * 60
        values = FreezerSignalBuilder(n, rng, cfg).build()
        assert len(values) == n

    def test_amplitude_grows(self):
        """Std-dev of last day must exceed std-dev of first day."""
        import numpy as np
        from src.core.config import GeneratorSettings
        from src.services.generator import FreezerSignalBuilder

        cfg = GeneratorSettings(
            simulation_days=7,
            freezer_amplitude_growth_per_day=1.0,
            freezer_initial_amplitude=0.1,
        )
        rng = np.random.default_rng(2)
        n = 7 * 24 * 60
        vals = FreezerSignalBuilder(n, rng, cfg).build()
        day = 24 * 60
        assert vals[-day:].std() > vals[:day].std()


class TestPOSSignalBuilder:
    def test_contains_zeros(self):
        """With high enough dropout rate, there must be zero-value entries."""
        import numpy as np
        from src.core.config import GeneratorSettings
        from src.services.generator import POSSignalBuilder

        cfg = GeneratorSettings(simulation_days=7, pos_dropout_probability=0.1)
        rng = np.random.default_rng(3)
        n = 7 * 24 * 60
        vals = POSSignalBuilder(n, rng, cfg).build()
        assert (vals == 0.0).sum() > 0

    def test_no_negative_values(self):
        import numpy as np
        from src.core.config import GeneratorSettings
        from src.services.generator import POSSignalBuilder

        cfg = GeneratorSettings(simulation_days=1)
        rng = np.random.default_rng(4)
        n = 24 * 60
        vals = POSSignalBuilder(n, rng, cfg).build()
        assert (vals >= 0).all()


class TestHebrewKB:
    def test_at_least_five_entries(self):
        from src.services.generator import HEBREW_KB

        assert len(HEBREW_KB) >= 5

    def test_all_values_are_strings(self):
        from src.services.generator import HEBREW_KB

        for key, val in HEBREW_KB.items():
            assert isinstance(val, str), f"{key} is not a string"

    def test_entries_contain_hebrew(self):
        """At least some characters should be in the Hebrew Unicode block."""
        from src.services.generator import HEBREW_KB

        hebrew_range = range(0x0590, 0x05FF + 1)
        for key, doc in HEBREW_KB.items():
            has_hebrew = any(ord(c) in hebrew_range for c in doc)
            assert has_hebrew, f"KB entry '{key}' contains no Hebrew characters"
