"""
Process monitoring and data collection
"""
import psutil
import time
from datetime import datetime
from core.classifier import ProcessClassifier


class ProcessMonitor:
    """Monitor system processes and collect metrics"""
    
    def __init__(self):
        self.classifier = ProcessClassifier(window_size=60)
        self.previous_io = {}  # Store previous I/O counters for rate calculation
        self.previous_time = {}  # Store previous measurement time
        self.process_cpu_cache = {}  # Cache for process objects to get accurate CPU %
    
    def get_all_processes(self):
        """
        Get information for all running processes
        
        Returns:
            list: List of process information dictionaries
        """
        processes = []
        current_time = time.time()
        
        for proc in psutil.process_iter(['pid', 'name', 'username', 'status', 
                                         'memory_percent', 
                                         'memory_info', 'num_threads', 'ppid',
                                         'create_time', 'nice', 'io_counters']):
            try:
                pinfo = proc.info
                pid = pinfo['pid']
                
                # Get CPU percentage with proper interval
                # First call establishes baseline, subsequent calls return actual usage
                try:
                    if pid not in self.process_cpu_cache:
                        self.process_cpu_cache[pid] = proc
                        cpu_percent = proc.cpu_percent(interval=0)
                    else:
                        cpu_percent = proc.cpu_percent(interval=0)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    cpu_percent = 0
                
                # Get I/O counters
                io_counters = pinfo.get('io_counters')
                if io_counters:
                    io_read = io_counters.read_bytes
                    io_write = io_counters.write_bytes
                    
                    # Calculate I/O rates
                    if pid in self.previous_io and pid in self.previous_time:
                        time_delta = current_time - self.previous_time[pid]
                        if time_delta > 0:
                            prev_io = self.previous_io[pid]
                            io_read_rate = (io_read - prev_io['read']) / time_delta
                            io_write_rate = (io_write - prev_io['write']) / time_delta
                        else:
                            io_read_rate = 0
                            io_write_rate = 0
                    else:
                        io_read_rate = 0
                        io_write_rate = 0
                    
                    # Store current values for next iteration
                    self.previous_io[pid] = {'read': io_read, 'write': io_write}
                    self.previous_time[pid] = current_time
                else:
                    io_read = 0
                    io_write = 0
                    io_read_rate = 0
                    io_write_rate = 0
                
                # Classify the process
                classification, avg_cpu, io_throughput = self.classifier.classify(
                    pid, cpu_percent, io_read, io_write
                )
                
                # Get memory info
                memory_info = pinfo.get('memory_info')
                rss = memory_info.rss if memory_info else 0
                vms = memory_info.vms if memory_info else 0
                
                # Calculate running time
                create_time = pinfo.get('create_time', 0)
                if create_time:
                    running_time = datetime.now() - datetime.fromtimestamp(create_time)
                    running_time_str = str(running_time).split('.')[0]
                else:
                    running_time_str = 'N/A'
                
                # Get number of file descriptors (Unix-like systems)
                try:
                    num_fds = proc.num_fds() if hasattr(proc, 'num_fds') else 0
                except (psutil.AccessDenied, AttributeError):
                    num_fds = 0
                
                process_data = {
                    'pid': pid,
                    'name': pinfo.get('name', 'N/A'),
                    'username': pinfo.get('username', 'N/A'),
                    'status': pinfo.get('status', 'N/A'),
                    'cpu_percent': cpu_percent,
                    'memory_percent': pinfo.get('memory_percent', 0) or 0,
                    'memory_rss': rss,
                    'memory_vms': vms,
                    'num_threads': pinfo.get('num_threads', 0),
                    'ppid': pinfo.get('ppid', 0),
                    'create_time': create_time,
                    'running_time': running_time_str,
                    'nice': pinfo.get('nice', 0),
                    'io_read_bytes': io_read,
                    'io_write_bytes': io_write,
                    'io_read_rate': io_read_rate,
                    'io_write_rate': io_write_rate,
                    'num_fds': num_fds,
                    'classification': classification,
                    'classification_color': self.classifier.get_classification_color(classification)
                }
                
                processes.append(process_data)
                
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        return processes
    
    def get_process_details(self, pid):
        """
        Get detailed information for a specific process
        
        Args:
            pid: Process ID
            
        Returns:
            dict: Detailed process information
        """
        try:
            proc = psutil.Process(pid)
            
            # Get CPU percent first (needs to be called separately for accurate reading)
            try:
                cpu_percent = proc.cpu_percent(interval=0.1)  # Small blocking interval for accuracy
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                cpu_percent = 0
            
            # Get all basic info
            with proc.oneshot():
                pinfo = proc.as_dict(attrs=[
                    'pid', 'name', 'username', 'status',
                    'memory_percent', 'memory_info', 'num_threads', 'ppid',
                    'create_time', 'nice', 'io_counters', 'exe', 'cwd',
                    'cmdline', 'environ', 'open_files'
                ])
            
            # Add the CPU percent we measured
            pinfo['cpu_percent'] = cpu_percent
            
            # Get connections separately (not available via as_dict)
            try:
                pinfo['connections'] = proc.net_connections()
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                pinfo['connections'] = []
            
            # Get CPU times
            cpu_times = proc.cpu_times()
            
            # Get memory maps (may require elevated privileges)
            try:
                memory_maps = proc.memory_maps(grouped=True)
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                memory_maps = []
            
            # Get children
            try:
                children = [child.pid for child in proc.children(recursive=False)]
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                children = []
            
            # Get classification
            classification, avg_cpu, io_throughput = self.classifier.classify(pid)
            
            details = {
                'basic_info': pinfo,
                'cpu_times': {
                    'user': cpu_times.user,
                    'system': cpu_times.system
                },
                'memory_maps': memory_maps,
                'children': children,
                'classification': classification,
                'avg_cpu': avg_cpu,
                'io_throughput': io_throughput
            }
            
            return details
            
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            return {'error': str(e)}
    
    def kill_process(self, pid, force=False):
        """
        Kill a process
        
        Args:
            pid: Process ID
            force: If True, use SIGKILL, otherwise SIGTERM
            
        Returns:
            tuple: (success, message)
        """
        try:
            proc = psutil.Process(pid)
            if force:
                proc.kill()  # SIGKILL
                return True, f"Process {pid} force killed"
            else:
                proc.terminate()  # SIGTERM
                return True, f"Process {pid} terminated"
        except psutil.NoSuchProcess:
            return False, "Process does not exist"
        except psutil.AccessDenied:
            return False, "Access denied (requires elevated privileges)"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def suspend_process(self, pid):
        """
        Suspend a process (SIGSTOP)
        
        Args:
            pid: Process ID
            
        Returns:
            tuple: (success, message)
        """
        try:
            proc = psutil.Process(pid)
            proc.suspend()
            return True, f"Process {pid} suspended"
        except psutil.NoSuchProcess:
            return False, "Process does not exist"
        except psutil.AccessDenied:
            return False, "Access denied (requires elevated privileges)"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def resume_process(self, pid):
        """
        Resume a suspended process (SIGCONT)
        
        Args:
            pid: Process ID
            
        Returns:
            tuple: (success, message)
        """
        try:
            proc = psutil.Process(pid)
            proc.resume()
            return True, f"Process {pid} resumed"
        except psutil.NoSuchProcess:
            return False, "Process does not exist"
        except psutil.AccessDenied:
            return False, "Access denied (requires elevated privileges)"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def change_priority(self, pid, nice_value):
        """
        Change process priority (nice value)
        
        Args:
            pid: Process ID
            nice_value: Nice value (-20 to 19, lower = higher priority)
            
        Returns:
            tuple: (success, message)
        """
        try:
            proc = psutil.Process(pid)
            proc.nice(nice_value)
            return True, f"Process {pid} priority changed to {nice_value}"
        except psutil.NoSuchProcess:
            return False, "Process does not exist"
        except psutil.AccessDenied:
            return False, "Access denied (requires elevated privileges)"
        except ValueError:
            return False, "Invalid nice value (must be -20 to 19)"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def cleanup(self):
        """Clean up resources"""
        # Clean up old process history
        current_pids = set(psutil.pids())
        stale_pids = set(self.classifier.process_history.keys()) - current_pids
        for pid in stale_pids:
            self.classifier.clear_process(pid)
            if pid in self.previous_io:
                del self.previous_io[pid]
            if pid in self.previous_time:
                del self.previous_time[pid]
            if pid in self.process_cpu_cache:
                del self.process_cpu_cache[pid]
