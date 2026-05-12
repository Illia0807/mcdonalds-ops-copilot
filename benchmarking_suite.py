import time
import json
import numpy as np
import polars as pl
from pathlib import Path
from typing import Dict, List

# Imports (make sure the paths are correct)
from src.services.generator import TelemetryGenerator
from src.services.analyzer.detector import HybridAnomalyDetector
from src.services.analyzer.config import DetectorSettings

class PerformanceBenchmark:
    def __init__(self):
        self.results = {}
        self.generator = TelemetryGenerator()
        self.detector = HybridAnomalyDetector(cfg=DetectorSettings())

    def run_suite(self):
        print("🚀 Starting MCD Ops Copilot Performance Benchmark...\n")

        # 1. Data generation test
        self._benchmark_step("Data Generation (7 days, 90k rows)", self._test_generation)

        # 2. Anomaly detection test (Cold Start - without cache)
        full_df = self.generator.generate()
        self._benchmark_step("Anomaly Detection (Cold Start)", lambda: self._test_detection(full_df))

        # 3. Batch processing test
        self._benchmark_step("Batch Processing (All Stores/Devices)", lambda: self._test_batch(full_df))

        # 4. JSON export latency test
        self._benchmark_step("JSON Export Latency", self._test_json_export)

        self._print_results()
        self._save_report()

    def _benchmark_step(self, name: str, func):
        start = time.perf_counter()
        func()
        end = time.perf_counter()
        self.results[name] = end - start
        print(f"✅ {name}: {self.results[name]:.4f}s")

    def _test_generation(self):
        return self.generator.generate()

    def _test_detection(self, df):
        # Testing on one slice (one store, one device)
        slice_df = df.filter((pl.col("store_id") == "IL-001") & (pl.col("device_type") == "FRYER"))
        return self.detector.analyze(slice_df)

    def _test_batch(self, df):
        # Simulating full check of all combinations
        for store in ["IL-001", "IL-002", "IL-003"]:
            for d_type in ["FRYER", "FREEZER", "POS"]:
                slice_df = df.filter((pl.col("store_id") == store) & (pl.col("device_type") == d_type))
                self.detector.analyze(slice_df)

    def _test_json_export(self):
        # Simulating the build and serialization of 100 alerts
        dummy_data = {"id": "test", "val": 0.5}
        for _ in range(100):
            json.dumps(dummy_data)

    def _print_results(self):
        print("\n" + "="*40)
        print("📊 PERFORMANCE SUMMARY")
        print("="*40)
        for step, duration in self.results.items():
            print(f"{step:.<30} {duration:>8.4f}s")
        print("="*40)

    def _save_report(self):
        with open("perf_report.json", "w") as f:
            json.dump(self.results, f, indent=4)
        print("\n💾 Report saved to 'perf_report.json'")

if __name__ == "__main__":
    benchmark = PerformanceBenchmark()
    benchmark.run_suite()