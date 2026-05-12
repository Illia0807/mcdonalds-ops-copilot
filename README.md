🍟 McDonald's Ops Copilot (MCD-Ops-V1)
Predictive Maintenance & Telemetry Analytics System — An intelligent monitoring dashboard combining industrial statistics (STL decomposition) and RAG architecture to manage a fleet of kitchen equipment.

📋 Project Overview
The system processes over 90,000 telemetry records per cycle. This project demonstrates a transition from reactive to Predictive Maintenance. By utilizing time-series decomposition, we identify hardware degradation (such as compressor wear or oil filter fouling) in its early stages before a total failure occurs.

🧠 Statistical Methods & Rationale
The engine utilizes an ensemble of strategies tailored to the specific physics of kitchen equipment:

STL Decomposition (Seasonal-Trend decomposition using LOESS):
Why: Kitchen telemetry (freezers, fryers) exhibits high seasonality due to heating/cooling cycles. STL allows us to isolate these cycles and search for anomalies specifically in the Residue (noise) or Trend components.

Linear Drift Analysis:
Application: FRYER. A gradual downward trend in average temperature under constant power indicates carbon buildup on heating elements or clogged oil filters.

Volatility Analysis (Rolling StdDev):
Application: FREEZER. An increase in temperature oscillation amplitude (increased volatility) is a classic symptom of compressor wear or refrigerant leakage.

Z-score & Point Anomaly:
Application: POS. Used for instantaneous detection of software glitches or data packet loss (e.g., sudden zero-transaction drops).

⚡ Performance Benchmarks


The system was stress-tested on a 7-day telemetry dataset across 3 stores (90,720 total records).

| Component | Metric | Result | Engineering Note |
| :--- | :--- | :--- | :--- |
| **Data Engine** | Generation Latency | **0.199s** | Powered by **Polars** vectorized operations |
| **Analysis Engine** | Cold Start (STL) | **~116s** | High-precision LOESS decomposition per device |
| **Network Scale** | Batch Processing | **~695s** | Full network diagnostic (**~11 min total cold start**) |
| **API Layer** | JSON Export Latency | **0.0008s** | Optimized Pydantic V2 serialization |

> **Performance Strategy:** The initial 11-minute "Cold Start" is a one-time computational cost for deep STL analysis. To ensure a seamless user experience, we implemented a robust caching layer using `st.cache_data`. After the initial run, switching between stores and exploring anomalies is near-instant (<0.1s).

📂 Full Project Structure
```text
mcdonalds-ops-copilot/
├── app.py                      # Streamlit Entry Point (UI & Cache Orchestration)
├── benchmarking_suite.py       # Performance profiling tool
├── smoke_test.py               # Rapid engine stability check
├── integration_test.py         # End-to-end validation: Sensor -> Detector -> RAG
├── tests/                      # UNIT TESTING SUITE
│   └── test_data_layer.py      # 22 tests: Pydantic schemas, signal physics, integrity
├── src/
│   ├── api/
│   │   └── schemas.py          # Data models (AnomalyEvent, DeviceType)
│   ├── core/
│   │   └── config.py           # Global Pydantic-Settings
│   ├── services/
│   │   ├── analyzer/           # BRAIN: Anomaly Detection (Strategy Pattern)
│   │   │   ├── detector.py     # Main signal dispatcher
│   │   │   └── strategies/     # Math algorithms (Fryer, Freezer, POS)
│   │   └── generator/          # HEART: Physical Signal Simulator
│   │       ├── generator.py    # Polars DataFrame assembly
│   │       ├── signals.py      # Signal builders (Drift, Oscillation)
│   │       └── kb.py           # Hebrew Maintenance Knowledge Base
│   └── web/                    # FACE: UI & Visualization
│       ├── charts.py           # Plotly interactive charts
│       ├── rag_bridge.py       # Contextual bridge to Knowledge Base
│       └── styles.py           # McDonald's Brand Identity (CSS)
└── requirements.txt            # Project dependencies
```

🧪 Quality Assurance (QA)
Unit Tests: 22/22 tests passed. Verified UUID validation, non-negative POS constraints, and Freezer amplitude growth logic.
Data Integrity: Ensured zero Null-values across 90k rows, which is critical for STL stability.
Smoke Testing: Confirmed system stability under heavy mathematical load.

Requirements
| Library | Version | Role |
| :--- | :--- | :--- |
| **Pydantic** | >=2.7 | Schema validation & configuration |
| **Polars** | >=0.20 | High-performance data processing |
| **Statsmodels** | >=0.14 | STL decomposition engine |
| **Plotly** | >=5.20 | Interactive visualizations |
| **Streamlit** | >=1.35 | Web Dashboard framework |

🛠 Installation & Setup
1.Clone and install dependencies:

pip install -r requirements.txt

2.Run tests (Required for math validation):
$env:PYTHONPATH = "."; pytest tests/test_data_layer.py

3.Launch the Dashboard:
streamlit run app.py

Developed by: [Illia Andriienko]

