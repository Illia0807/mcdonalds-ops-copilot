# 🍟 McDonald's Ops Copilot (MCD-Ops-V1)
### Predictive Maintenance, Telemetry Analytics & AI-Driven Diagnostics System

An intelligent monitoring dashboard combining industrial statistics (STL decomposition), isolated RAG architecture, and LLM-powered orchestration to manage a fleet of kitchen equipment.

---

## 📋 Project Overview
The system processes over 90,000 telemetry records per cycle, demonstrating a shift from reactive to **Predictive Maintenance**. By utilizing time-series decomposition, we identify hardware degradation (such as compressor wear or oil filter fouling) in its early stages before total failure occurs. Mangers are empowered with real-time, context-aware operational advice delivered via an interactive AI Assistant.

---

## 🧠 Technical Architecture & Statistical Methods

The engine utilizes an ensemble of strategies tailored to the specific physics of kitchen equipment:

* **STL Decomposition (Seasonal-Trend decomposition using LOESS):**
    Kitchen telemetry (freezers, fryers) exhibits high seasonality due to heating/cooling cycles. STL isolates these cycles to detect anomalies specifically in the Residue (noise) or Trend components.
* **Linear Drift Analysis:**
    *Application: FRYER.* A gradual downward trend in average temperature under constant power indicates carbon buildup on heating elements (fouling) or clogged oil filters.
* **Volatility Analysis (Rolling StdDev):**
    *Application: FREEZER.* An increase in temperature oscillation amplitude is a classic symptom of compressor wear or refrigerant leakage.
* **Z-score & Point Anomaly:**
    *Application: POS.* Used for instantaneous detection of software glitches, hardware disconnects, or data packet loss (e.g., sudden zero-transaction drops).
* **Isolated RAG Engine (Groq + Llama 3.1):**
    An interactive diagnostic chat wrapped in strict **RTL (Right-to-Left)** styling for Hebrew production environments. The chat utilizes a custom session state state-machine to mathematically isolate conversation history per individual incident, entirely mitigating context leakage between different hardware systems.

---

## ⚡ Performance Benchmarks

The system was stress-tested on a 7-day telemetry dataset across 3 stores (90,720 total records).

| Component | Metric | Result | Engineering Note |
| :--- | :--- | :--- | :--- |
| **Data Engine** | Generation Latency | **0.199s** | Powered by **Polars** vectorized operations |
| **Analysis Engine** | Cold Start (STL) | **~116s** | High-precision LOESS decomposition per device |
| **Network Scale** | Batch Processing | **~695s** | Full network diagnostic (**~11 min total cold start**) |
| **API Layer** | JSON Export Latency | **0.0008s** | Optimized Pydantic V2 serialization |
| **AI Orchestration**| Context Isolation Response| **Instant** | Scoped via unique hash keys per anomaly |

> **Performance Strategy:** The initial 11-minute "Cold Start" is a one-time computational cost for deep STL analysis. To ensure a seamless user experience, we implemented a robust caching layer using `st.cache_data`. After the initial run, switching between stores, devices, and exploring anomalies is near-instant (<0.1s).

---

## 📂 Full Project Structure
```
mcdonalds-ops-copilot/
├── app.py                      # Streamlit Entry Point (UI & Cache Orchestration)
├── benchmarking_suite.py       # Performance profiling tool
├── smoke_test.py               # Rapid engine stability check
├── integration_test.py         # End-to-end validation: Sensor -> Detector -> RAG
├── demo_scenarios.txt          # Golden Runs & QA Verification logs (Fryer/Freezer/POS)
├── tests/                      # AUTOMATED TESTING SUITE (pytest)
│   ├── test_chat.py            # Chat session state isolation & payload integrity tests
│   └── test_data_layer.py      # 22 tests: Pydantic schemas, signal physics, and data integrity
├── data/                       # KNOWLEDGE BASE LAYER
│   └── kb/                     # Local document storage for RAG grounding
│       ├── fryer.md            # Maintenance regulations for deep fryers (Hebrew)
│       ├── freezer.md          # Food safety & troubleshooting guides for walk-in freezers (Hebrew)
│       └── pos.md              # IT network recovery procedures for POS terminals (Hebrew)
├── src/
│   ├── api/
│   │   └── schemas.py          # Data models (AnomalyEvent, DeviceType)
│   ├── core/
│   │   └── config.py           # Global Pydantic-Settings & Environment Loading
│   ├── services/
│   │   ├── analyzer/           # BRAIN: Anomaly Detection Engine (Strategy Pattern)
│   │   │   ├── detector.py     # Main signal dispatcher (Hybrid Detector)
│   │   │   ├── chat_orchestrator.py # Groq LLM Gateway & Context Grounding Engine
│   │   │   ├── rag_retriever.py# Knowledge Base vector/keyword query matching
│   │   │   └── strategies/     # Mathematical algorithms for anomaly tracking
│   │   │       ├── fryer.py    # STL trend component & linear drift modeling
│   │   │       ├── freezer.py  # STL residue component & rolling volatility analysis
│   │   │       └── pos.py      # Z-score outlier detection & network drops tracking
│   │   └── generator/          # HEART: Physical Signal Simulator
│   │       ├── generator.py    # Vectorized Polars DataFrame assembly
│   │       ├── signals.py      # Signal builders (Drift, Oscillation, Noise)
│   │       └── kb.py           # Static Hebrew Maintenance Knowledge Base data
│   └── web/                    # FACE: UI & Visualization Components
│       ├── charts.py           # Plotly interactive time-series charts
│       ├── components.py       # Render KPI summary cards and data tables
│       ├── chat_ui.py          # Isolated RTL Chat UI Component with Session Scoping
│       ├── rag_bridge.py       # Contextual bridge to Knowledge Base (JSON generator)
│       └── styles.py           # McDonald's Brand Identity & Strict RTL CSS injection
└── requirements.txt            # Project dependencies

```
🧪 Quality Assurance (QA) & Grounding
Automated Testing Suite: 24/24 tests passed via pytest. Verifies session state isolation keys, Pydantic constraints, UUID validation, and signal physics logic.

Deterministic RAG Grounding: Evaluated using pre-computed validation scripts (demo_scenarios.txt). Implements a Zero-Hallucination Guardrail—if the local maintenance knowledge base lacks context, the Copilot securely triggers a fallback state rather than inventing procedures.

Data Integrity: Ensured zero Null-values across 90k rows, which is critical for time-series decomposition stability.

🛠 Installation & Setup
1. Clone and Install Dependencies:
pip install -r requirements.txt

2. Configure Environment Variables:
Create a .env file in the root directory:
GROQ_API_KEY=your_groq_api_key_here

3. Run Automated Tests (Required for Validation):
pytest

4. Launch the Dashboard:
streamlit run app.py

Developed by: Illia Andriienko