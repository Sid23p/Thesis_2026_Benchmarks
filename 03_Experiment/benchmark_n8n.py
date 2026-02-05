import docker
import time
import threading
import statistics

# --- CONFIGURATION ---
CONTAINER_NAME = "n8n-thesis-benchmark"
LOG_FILE = './logs/n8n_benchmark_stats.csv'

class DockerMonitor:
    def __init__(self, container_name):
        self.client = docker.from_env()
        self.container = self.client.containers.get(container_name)
        self.stats_list = []
        self.running = False

    def monitor(self):
        print(f"   [Monitor] Attached to {CONTAINER_NAME}...")
        while self.running:
            try:
                # Grab live stats from Docker Engine
                stats = self.container.stats(stream=False)
                
                # Calculate Memory (MB)
                mem_usage = stats['memory_stats']['usage'] / (1024 * 1024)
                
                # Calculate CPU %
                cpu_delta = stats['cpu_stats']['cpu_usage']['total_usage'] - stats['precpu_stats']['cpu_usage']['total_usage']
                system_delta = stats['cpu_stats']['system_cpu_usage'] - stats['precpu_stats']['system_cpu_usage']
                number_cpus = stats['cpu_stats']['online_cpus']
                
                if system_delta > 0 and cpu_delta > 0:
                    cpu_percent = (cpu_delta / system_delta) * number_cpus * 100.0
                else:
                    cpu_percent = 0.0

                self.stats_list.append(mem_usage)
                # Sleep 0.5s to avoid overloading the CPU just by monitoring
                time.sleep(0.5) 
            except Exception as e:
                print(f"Monitor Error: {e}")
                break

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self.monitor)
        self.thread.start()

    def stop(self):
        self.running = False
        self.thread.join()
        
    def get_max_ram(self):
        if not self.stats_list: return 0
        return max(self.stats_list)

if __name__ == "__main__":
    print("="*40)
    print("n8n BENCHMARK MONITOR")
    print("1. Go to your browser (http://localhost:5678)")
    print("2. Open 'Benchmark_v1'")
    print("3. Click 'Execute Workflow'")
    print("4. WATCH TERMINAL: Press Ctrl+C immediately when workflow finishes.")
    print("="*40)
    
    monitor = DockerMonitor(CONTAINER_NAME)
    monitor.start()
    
    start_time = time.time()
    
    try:
        while True:
            elapsed = time.time() - start_time
            print(f"\rWaiting for completion... Elapsed: {elapsed:.1f}s", end="")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n>>> Stopping Monitor...")
        monitor.stop()
        
    max_ram = monitor.get_max_ram()
    
    print("\n" + "="*30)
    print(f"n8n PEAK RAM: {max_ram:.2f} MB")
    print("="*30)