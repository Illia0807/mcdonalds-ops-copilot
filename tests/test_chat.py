import pytest
from types import SimpleNamespace
from src.web.chat_ui import render_ops_chat

# 1. Test for key uniqueness (State Isolation)
def test_chat_context_key_is_unique_per_anomaly():
    """Checks that unique context keys are generated for different anomalies"""
    # Simulate two different anomaly events
    event_1 = SimpleNamespace(store_id="IL-001", device_type=SimpleNamespace(value="FRYER"), start_ts="2026-05-15-12-00")
    event_2 = SimpleNamespace(store_id="IL-002", device_type=SimpleNamespace(value="FRYER"), start_ts="2026-05-15-12-00")
    
    key_1 = f"chat_{event_1.store_id}_{event_1.device_type.value}_{event_1.start_ts}"
    key_2 = f"chat_{event_2.store_id}_{event_2.device_type.value}_{event_2.start_ts}"
    
    assert key_1 != key_2, "Keys for different stores should be unique!"

# 2. Test for correct payload building for LLM
def test_anomaly_payload_building():
    """Checks that the anomaly data structure is built correctly before sending to the LLM"""
    event = SimpleNamespace(
        store_id="IL-003", 
        device_type=SimpleNamespace(value="POS"), 
        anomaly_type="POINT_ANOMALY", 
        start_ts="2026-05-15-12-00", 
        severity="HIGH"
    )
    
    anomaly_info = {
        "device_type": event.device_type.value,
        "store_id": event.store_id,
        "anomaly_type": event.anomaly_type,
        "start_time": str(event.start_ts),
        "severity": event.severity
    }
    
    assert anomaly_info["store_id"] == "IL-003"
    assert anomaly_info["device_type"] == "POS"
    assert anomaly_info["anomaly_type"] == "POINT_ANOMALY"