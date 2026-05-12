import sys
from pathlib import Path
import streamlit as st
import polars as pl
import json

# ── Bootstrap ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.web.styles import inject_mcd_styles, DEVICE_META
from src.web.charts import create_main_chart
from src.web.components import render_kpi_cards, render_anomaly_table
from src.web.rag_bridge import get_rag_recommendation

from src.services.generator import TelemetryGenerator
from src.services.analyzer.detector import HybridAnomalyDetector

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="MCD Ops Copilot", page_icon="🍟", layout="wide")
inject_mcd_styles()

# ── Global Cache ──────────────────────────────────────────

@st.cache_data(show_spinner="⚙️ Generating 7-day telemetry dataset...")
def load_full_data():
    return TelemetryGenerator().generate()

@st.cache_data(show_spinner="🚀 INITIALIZING SYSTEM: Running Full Network Diagnostics (11 min avg)...")
def get_all_events_precomputed(_df):
    """
    Conducts analysis of ALL stores and devices in a single pass.
    The result is cached in Streamlit.
    """
    detector = HybridAnomalyDetector()
    return detector.analyze_batch(_df)

# ── Main UI ──────────────────────────────────────────────────────────────────
def main():
    # 1. Sidebar:First, we let the user select the parameters
    with st.sidebar:
        st.markdown('<div style="text-align:center; font-size:2.5rem;">🍟</div>', unsafe_allow_html=True)
        st.title("Ops Copilot")
        store_id = st.selectbox("Store Selection", ["IL-001", "IL-002", "IL-003"])
        device_type = st.radio("Device Type", ["FRYER", "FREEZER", "POS"], 
                               format_func=lambda d: f"{DEVICE_META[d]['icon']} {d}")
        st.divider()
        st.caption("v1.2 | Full Network Cache Enabled")

    # 2. Data Loading and Calculation (Eager Loading)
    df_raw = load_full_data()
    # Вот здесь происходит магия: система считает всё сразу
    all_events = get_all_events_precomputed(df_raw)

    # 3. Instantaneous Filtering for the Selected Screen
    # This takes only a fraction of a second
    current_events = [
        e for e in all_events 
        if e.store_id == store_id and e.device_type.value == device_type
    ]
    
    slice_df = df_raw.filter(
        (pl.col("store_id") == store_id) & (pl.col("device_type") == device_type)
    )

    # 4. Header & Dashboard Rendering
    meta = DEVICE_META[device_type]
    st.markdown(f"## {meta['icon']} {store_id} · {device_type} Dashboard")
    st.markdown("---")

    # KPI Row
    render_kpi_cards(current_events, store_id, device_type)
    
    # Chart
    st.markdown('<div class="section-header">Telemetry Signal Analysis</div>', unsafe_allow_html=True)
    fig = create_main_chart(slice_df, current_events, device_type, store_id)
    st.plotly_chart(fig, use_container_width=True)

    # Table & Deep Dive
    col_left, col_right = st.columns([1, 1], gap="large")
    
    with col_left:
        selected_idx = render_anomaly_table(current_events)

    with col_right:
        if current_events and selected_idx is not None:
            event = current_events[selected_idx]
            payload = get_rag_recommendation(event)
            
            st.markdown('<div class="section-header">Deep Dive · Hebrew RAG</div>', unsafe_allow_html=True)
            st.markdown(f"""
                <div class="hebrew-block">
                    <b>{payload['anomaly_summary_he']}</b><br><br>
                    <u>צעדי תגובה מומלצים:</u>
                    <ul class="hebrew-actions">
                        {"".join(f"<li>{a}</li>" for a in payload['recommended_actions_he'])}
                    </ul>
                </div>
            """, unsafe_allow_html=True)
            
            st.download_button(
                "⬇️ Download Alert JSON",
                data=json.dumps(payload, ensure_ascii=False, indent=2),
                file_name=f"alert_{store_id}_{device_type}.json",
                mime="application/json"
            )

if __name__ == "__main__":
    main()