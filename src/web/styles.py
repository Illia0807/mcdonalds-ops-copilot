import streamlit as st

def inject_mcd_styles():
    """Injecting McDonald's brand styles and strict RTL support for Hebrew components."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    
    :root {
        --mcd-yellow: #FFC72C; --mcd-red: #DA291C; --mcd-dark: #27251F;
        --mcd-surface: #F8F9FA; --mcd-border: #E9ECEF;
        --sev-high: #DA291C; --sev-medium: #FF8C00; --sev-low: #28A745;
    }

    [data-testid="stSidebar"] { background: var(--mcd-dark); }
    [data-testid="stSidebar"] * { color: #F0F0F0 !important; }
    
    .kpi-card { 
        background: #FFFFFF; border: 1px solid var(--mcd-border); 
        border-radius: 12px; padding: 18px; text-align: center; 
        box-shadow: 0 1px 4px rgba(0,0,0,.06);
    }
    
    .hebrew-block { 
        direction: rtl; text-align: right; background: #FAFAFA; 
        padding: 16px; border-radius: 8px; border: 1px solid #E9ECEF; 
    }
    
    .section-header { 
        font-size: 0.75rem; font-weight: 600; text-transform: uppercase; 
        color: #6C757D; border-bottom: 2px solid var(--mcd-yellow); 
        padding-bottom: 4px; margin-bottom: 16px;
    }
    
    hr.mcd { border: none; border-top: 2px solid var(--mcd-yellow); margin: 20px 0; }

    /* ── STYLES FOR INTERACTIVE RTL CHAT ── */
    [data-testid="stChatMessage"], [data-testid="stChatMessageContent"] {
        direction: rtl !important;
        text-align: right !important;
    }
    
    [data-testid="stChatInput"] textarea {
        direction: rtl !important;
        text-align: right !important;
    }
    
    [data-testid="stVerticalBlockBorderWrapper"] {
        direction: rtl !important;
    }
    
    .stSpinner { direction: rtl !important; }
    </style>
    """, unsafe_allow_html=True)

# Constants for display
DEVICE_META = {
    "FRYER":   {"icon": "🍟", "signal": "oil_temperature", "unit": "°C"},
    "FREEZER": {"icon": "🧊", "signal": "cabinet_temperature", "unit": "°C"},
    "POS":     {"icon": "🖥️", "signal": "transactions_per_minute", "unit": "tx/min"},
}