import sys
from pathlib import Path
import streamlit as st
import polars as pl
import json

# ── Bootstrap ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Web UI Imports
from src.web.styles import inject_mcd_styles, DEVICE_META
from src.web.charts import create_main_chart
from src.web.components import render_kpi_cards, render_anomaly_table
from src.web.chat_ui import render_ops_chat  # Наш новый компонент
from src.web.rag_bridge import get_rag_recommendation

# Service imports
from src.core.config import settings
from src.services.generator import TelemetryGenerator
from src.services.analyzer.detector import HybridAnomalyDetector
from src.services.analyzer.chat_orchestrator import ChatOrchestrator
from src.services.analyzer.rag_retriever import RagRetriever

# ── Service Initialization and Caching ────────────────────────────────────────────────
@st.cache_resource
def get_chat_orchestrator():
    """Initializing the LLM chat orchestrator."""
    retriever = RagRetriever()
    return ChatOrchestrator(retriever=retriever, api_key=settings.groq_api_key)

chat_orchestrator = get_chat_orchestrator()

@st.cache_data(show_spinner="⚙️ Generating 7-day telemetry dataset...")
def load_full_data():
    return TelemetryGenerator().generate()

@st.cache_data(show_spinner="🚀 INITIALIZING SYSTEM: Running Full Network Diagnostics (11 min avg)...")
def get_all_events_precomputed(_df):
    detector = HybridAnomalyDetector()
    return detector.analyze_batch(_df)

# ── Main UI Layout ───────────────────────────────────────────────────────────
def main():
    st.set_page_config(page_title="MCD Ops Copilot", page_icon="🍟", layout="wide")
    inject_mcd_styles()

    # 1. Sidebar Control Panel
    with st.sidebar:
        st.markdown('<div style="text-align:center; font-size:2.5rem;">🍟</div>', unsafe_allow_html=True)
        st.title("Ops Copilot")
        store_id = st.selectbox("Store Selection", ["IL-001", "IL-002", "IL-003"])
        device_type = st.radio("Device Type", ["FRYER", "FREEZER", "POS"], 
                               format_func=lambda d: f"{DEVICE_META[d]['icon']} {d}")
        st.divider()
        st.caption("v1.2 | Full Network Cache Enabled")

    # 2. Data Infrastructure (Eager Loading)
    df_raw = load_full_data()
    all_events = get_all_events_precomputed(df_raw)

    # 3. Real-time Filtering
    current_events = [
        e for e in all_events 
        if e.store_id == store_id and e.device_type.value == device_type
    ]
    
    slice_df = df_raw.filter(
        (pl.col("store_id") == store_id) & (pl.col("device_type") == device_type)
    )

    # 4. Render Dashboard
    meta = DEVICE_META[device_type]
    st.markdown(f"## {meta['icon']} {store_id} · {device_type} Dashboard")
    st.markdown("---")

    # KPI Summary Cards
    render_kpi_cards(current_events, store_id, device_type)
    
    # Plotly Chart
    st.markdown('<div class="section-header">Telemetry Signal Analysis</div>', unsafe_allow_html=True)
    fig = create_main_chart(slice_df, current_events, device_type, store_id)
    st.plotly_chart(fig, use_container_width=True)

    # Main Workspace: Table vs AI Insights
    col_left, col_right = st.columns([1, 1], gap="large")
    
    with col_left:
        selected_idx = render_anomaly_table(current_events)

    with col_right:
        if current_events and selected_idx is not None:
            event = current_events[selected_idx]
            payload = get_rag_recommendation(event)
            
            # Static RAG Block (Hebrew Summary)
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

            # --- CALL MODULAR INTERACTIVE CHAT ---
            render_ops_chat(event, chat_orchestrator)

if __name__ == "__main__":
    main()