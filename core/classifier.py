"""
Process classification as CPU-bound, I/O-bound, Mixed, or Idle
"""
from collections import deque
from datetime import datetime, timedelta


class ProcessClassifier:
    """Classify processes based on resource usage patterns"""
    
    # Classification thresholds
    CPU_BOUND_CPU_THRESHOLD = 70  # CPU % above this
    CPU_BOUND_IO_THRESHOLD = 20   # I/O wait % below this
    
    IO_BOUND_IO_THRESHOLD = 50    # I/O wait % above this
    IO_BOUND_CPU_THRESHOLD = 30   # CPU % below this
    
    IDLE_CPU_THRESHOLD = 5        # CPU % below this
    IDLE_IO_THRESHOLD = 5         # I/O operations below this
    
    def __init__(self, window_size=60):
        """
        Initialize classifier with sliding window
        
        Args:
            window_size: Time window in seconds for classification
        """
        self.window_size = window_size
        self.process_history = {}  # pid -> deque of measurements
    
    def add_measurement(self, pid, cpu_percent, io_read_bytes, io_write_bytes, timestamp=None):
        """
        Add a measurement for a process
        
        Args:
            pid: Process ID
            cpu_percent: CPU usage percentage
            io_read_bytes: Bytes read
            io_write_bytes: Bytes written
            timestamp: Measurement timestamp (default: now)
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        if pid not in self.process_history:
            self.process_history[pid] = deque(maxlen=self.window_size)
        
        measurement = {
            'timestamp': timestamp,
            'cpu_percent': cpu_percent,
            'io_read_bytes': io_read_bytes,
            'io_write_bytes': io_write_bytes
        }
        
        self.process_history[pid].append(measurement)
        
        # Clean old measurements
        self._clean_old_measurements(pid)
    
    def _clean_old_measurements(self, pid):
        """Remove measurements older than window_size"""
        if pid not in self.process_history:
            return
        
        cutoff_time = datetime.now() - timedelta(seconds=self.window_size)
        history = self.process_history[pid]
        
        # Remove old measurements from the left
        while history and history[0]['timestamp'] < cutoff_time:
            history.popleft()
    
    def classify(self, pid, current_cpu=None, current_io_read=None, current_io_write=None):
        """
        Classify a process based on its history
        
        Args:
            pid: Process ID
            current_cpu: Current CPU percentage (optional, adds to history)
            current_io_read: Current I/O read bytes (optional)
            current_io_write: Current I/O write bytes (optional)
            
        Returns:
            tuple: (classification, cpu_avg, io_throughput)
                classification: 'CPU-Bound', 'I/O-Bound', 'Mixed', or 'Idle'
        """
        # Add current measurement if provided
        if current_cpu is not None:
            self.add_measurement(
                pid, 
                current_cpu, 
                current_io_read or 0, 
                current_io_write or 0
            )
        
        if pid not in self.process_history or not self.process_history[pid]:
            return 'Unknown', 0, 0
        
        history = self.process_history[pid]
        
        # Calculate averages
        cpu_values = [m['cpu_percent'] for m in history]
        avg_cpu = sum(cpu_values) / len(cpu_values) if cpu_values else 0
        
        # Calculate I/O throughput (bytes per second)
        if len(history) >= 2:
            first = history[0]
            last = history[-1]
            time_diff = (last['timestamp'] - first['timestamp']).total_seconds()
            
            if time_diff > 0:
                io_read_diff = last['io_read_bytes'] - first['io_read_bytes']
                io_write_diff = last['io_write_bytes'] - first['io_write_bytes']
                io_throughput = (io_read_diff + io_write_diff) / time_diff
            else:
                io_throughput = 0
        else:
            io_throughput = 0
        
        # Classify based on patterns
        classification = self._determine_classification(avg_cpu, io_throughput)
        
        return classification, avg_cpu, io_throughput
    
    def _determine_classification(self, avg_cpu, io_throughput):
        """
        Determine classification based on CPU and I/O metrics
        
        Args:
            avg_cpu: Average CPU percentage
            io_throughput: I/O throughput in bytes/sec
            
        Returns:
            str: Classification label
        """
        # Convert I/O throughput to MB/s for easier thresholding
        io_mb_per_sec = io_throughput / (1024 * 1024)
        
        # Idle: Low CPU and low I/O
        if avg_cpu < self.IDLE_CPU_THRESHOLD and io_mb_per_sec < 0.1:
            return 'Idle'
        
        # CPU-Bound: High CPU, low I/O
        if avg_cpu > self.CPU_BOUND_CPU_THRESHOLD and io_mb_per_sec < 1:
            return 'CPU-Bound'
        
        # I/O-Bound: Low CPU, high I/O
        if avg_cpu < self.IO_BOUND_CPU_THRESHOLD and io_mb_per_sec > 5:
            return 'I/O-Bound'
        
        # Mixed: Moderate CPU and I/O
        if avg_cpu > 10 or io_mb_per_sec > 0.5:
            return 'Mixed'
        
        # Default to Idle for low activity
        return 'Idle'
    
    def get_classification_color(self, classification):
        """Get color code for classification"""
        colors = {
            'CPU-Bound': '#FF6B6B',  # Red
            'I/O-Bound': '#4ECDC4',  # Blue
            'Mixed': '#95E1D3',      # Green
            'Idle': '#B0B0B0',       # Gray
            'Unknown': '#CCCCCC'     # Light gray
        }
        return colors.get(classification, '#CCCCCC')
    
    def clear_process(self, pid):
        """Remove process history"""
        if pid in self.process_history:
            del self.process_history[pid]
