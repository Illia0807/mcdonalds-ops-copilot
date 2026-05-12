import plotly.graph_objects as go
import pandas as pd
from src.web.styles import DEVICE_META

def create_main_chart(df, events, device_type, store_id):
    """Creating an interactive graph with anomalies."""
    meta = DEVICE_META[device_type]
    pdf = df.to_pandas()
    pdf["timestamp"] = pd.to_datetime(pdf["timestamp"])

    fig = go.Figure()

    # Signal line
    fig.add_trace(go.Scattergl(
        x=pdf["timestamp"], y=pdf["value"],
        mode="lines", name=meta["signal"],
        line=dict(color="#4A90D9", width=1.5)
    ))

    # Anomaly zones
    colors = {"HIGH": "rgba(218,41,28,0.15)", "MEDIUM": "rgba(255,140,0,0.12)", "LOW": "rgba(40,167,69,0.1)"}
    for event in events:
        fig.add_vrect(
            x0=event.start_ts, x1=event.end_ts,
            fillcolor=colors.get(event.severity.value, "rgba(200,200,200,0.1)"),
            line_width=0, layer="below"
        )

    fig.update_layout(
        height=400, margin=dict(l=0, r=0, t=40, b=0),
        xaxis=dict(rangeslider=dict(visible=True, thickness=0.05)),
        plot_bgcolor="white"
    )
    return fig