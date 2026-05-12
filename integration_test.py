import polars as pl
from src.services.generator import TelemetryGenerator
from src.services.analyzer.detector import HybridAnomalyDetector
from src.core.config import settings

def run_integration():
    settings.generator.simulation_days = 2
    print("🚜 Step 1: Generate synthetic data...")
    gen = TelemetryGenerator()
    df = gen.generate()
    print(f"✅ Created {len(df)} records.")

    print("\n🧠 Step 2: Running hybrid detector...")
    detector = HybridAnomalyDetector()
    
    # Используем analyze_batch, чтобы прогнать сразу всё
    events = detector.analyze_batch(df)
    
    print(f"✅ Detected events: {len(events)}")
    
    print("\n--- List of anomalies ---")
    for i, e in enumerate(events):
        print(f"{i+1}. [{e.severity.value}] {e.device_type.value} | {e.anomaly_type}")
        print(f"   Start: {e.start_ts} | End: {e.end_ts}")
        print(f"   Summary: {e.context_summary[:100]}...")
        print("-" * 30)

if __name__ == "__main__":
    run_integration()