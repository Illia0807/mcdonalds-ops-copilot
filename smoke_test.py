import polars as pl
import matplotlib.pyplot as plt
from src.services.generator import TelemetryGenerator

def run_test():
    print("🚀 Launching the data generator...")
    gen = TelemetryGenerator()
    
   # Generate a DataFrame
    df = gen.generate()
    
    print(f"✅ Created {len(df)} records.")
    print("\n--- First 5 rows of telemetry ---")
    print(df.head())
    
    print("\n--- Statistics by devices ---")
    stats = df.group_by("device_type").agg(
        pl.count(),
        pl.col("value").mean().alias("mean_value"),
        pl.col("value").max().alias("max_value")
    )
    print(stats)

    # Hebrew KB Check
    print("\n--- Checking Hebrew KB ---")
    kb_keys = list(gen.hebrew_kb.keys())
    print(f"Available instructions: {len(kb_keys)}")
    print(f"Example header: {kb_keys[0]}")



if __name__ == "__main__":
    run_test()