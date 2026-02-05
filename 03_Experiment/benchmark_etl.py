import pandas as pd
import time
import psutil
import os
import threading

# --- CONFIGURATION (Adapted to your structure) ---
# We go up one level (..) then into '04_Raw Data'
INPUT_FILE = '../04_Raw Data/thesis_benchmark_data.csv'
OUTPUT_FILE = './python_output.csv'
LOG_FILE = './logs/python_benchmark_stats.csv'

# Ensure logs directory exists
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

class PerformanceMonitor:
    def __init__(self):
        self.cpu_usage = []
        self.memory_usage = []
        self.running = False

    def monitor(self):
        while self.running:
            self.cpu_usage.append(psutil.cpu_percent(interval=0.1))
            self.memory_usage.append(psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024))
            
    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self.monitor)
        self.thread.start()

    def stop(self):
        self.running = False
        self.thread.join()
        
    def get_stats(self):
        avg_cpu = sum(self.cpu_usage) / len(self.cpu_usage) if self.cpu_usage else 0
        max_ram = max(self.memory_usage) if self.memory_usage else 0
        return avg_cpu, max_ram

def run_etl():
    print(f">>> Reading CSV: {INPUT_FILE}")
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(f"Cannot find file at: {os.path.abspath(INPUT_FILE)}")
        
    df = pd.read_csv(INPUT_FILE)
    print(f"Data Loaded: {len(df)} rows.")
    
    # 1. Filter (Standard Thesis Logic)
    if 'trip_distance' in df.columns:
        df = df[df['trip_distance'] > 0]
    
    # 2. Calculation
    if 'total_amount' in df.columns and 'trip_distance' in df.columns:
        df['cost_per_mile'] = df['total_amount'] / df['trip_distance']

    # 3. Write
    print(f"Saving to {OUTPUT_FILE}...")
    df.to_csv(OUTPUT_FILE, index=False)

if __name__ == "__main__":
    monitor = PerformanceMonitor()
    start_time = time.time()
    monitor.start()
    
    try:
        run_etl()
        print("Success!")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        monitor.stop()
        
    duration = time.time() - start_time
    avg_cpu, max_ram = monitor.get_stats()
    
    print("\n" + "="*30)
    print(f"RESULTS: {duration:.2f}s | RAM: {max_ram:.2f}MB")
    print("="*30)