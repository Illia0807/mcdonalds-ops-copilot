import streamlit as st
import pandas as pd
from datetime import datetime, timezone
from src.api.schemas import Severity
from src.web.styles import DEVICE_META

def render_kpi_cards(events, store_id, device_type):
    """Rendering the top KPI cards."""
    total = len(events)
    high = sum(1 for e in events if e.severity == Severity.HIGH)
    medium = sum(1 for e in events if e.severity == Severity.MEDIUM)
    low = sum(1 for e in events if e.severity == Severity.LOW)

    # Logic for system status
    if high > 0:
        health = ("🔴", "CRITICAL", "color: #DA291C;")
    elif medium > 0:
        health = ("🟡", "WARNING", "color: #FF8C00;")
    else:
        health = ("🟢", "HEALTHY", "color: #28A745;")

    cols = st.columns(5)
    metrics = [
        (total, "Total Anomalies", "#0D6EFD"),
        (high, "HIGH Severity", "#DA291C"),
        (medium, "MEDIUM Severity", "#FF8C00"),
        (low, "LOW Severity", "#28A745"),
    ]

    for i, (val, label, color) in enumerate(metrics):
        with cols[i]:
            st.markdown(f"""
                <div class="kpi-card">
                    <div style="font-size: 2rem; font-weight: 700; color: {color};">{val}</div>
                    <div style="font-size: 0.78rem; color: #6C757D; text-transform: uppercase;">{label}</div>
                </div>
            """, unsafe_allow_html=True)
    
    with cols[4]:
        st.markdown(f"""
            <div class="kpi-card">
                <div style="font-size: 1.5rem; font-weight: 700; {health[2]}">{health[0]} {health[1]}</div>
                <div style="font-size: 0.78rem; color: #6C757D; text-transform: uppercase;">System Health</div>
            </div>
        """, unsafe_allow_html=True)

def render_anomaly_table(events):
    """Table of anomalies with a selection for Deep Dive."""
    if not events:
        st.info("✅ No anomalies detected for this selection.", icon="✅")
        return None

    st.markdown('<div class="section-header">Detected Anomaly Windows</div>', unsafe_allow_html=True)
    
    rows = []
    for i, e in enumerate(events):
        duration_min = int((e.end_ts - e.start_ts).total_seconds() / 60)
        rows.append({
            "#": i + 1,
            "Start (UTC)": e.start_ts.strftime("%Y-%m-%d %H:%M"),
            "Duration": f"{duration_min} min",
            "Type": e.anomaly_type,
            "Severity": e.severity.value,
        })

    df = pd.DataFrame(rows)
    
    # Table styling (using .map instead of deprecated .applymap)
    def _style_sev(val):
        colors = {"HIGH": "background-color: #FDECEA", "MEDIUM": "background-color: #FFF3CD", "LOW": "background-color: #D4EDDA"}
        return colors.get(val, "")

    st.dataframe(df.style.map(_style_sev, subset=["Severity"]), width="stretch", height=220)

    options = [f"#{i+1} — {e.start_ts.strftime('%m-%d %H:%M')} [{e.severity.value}]" for i, e in enumerate(events)]
    selected = st.selectbox("🔎 Select anomaly for Deep Dive:", options=options)
    return options.index(selected)