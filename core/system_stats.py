"""
System statistics collection
"""
import psutil
from datetime import datetime


class SystemStats:
    """Collect system-wide statistics"""
    
    @staticmethod
    def get_system_info():
        """Get comprehensive system information"""
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1, percpu=True)
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            disk_io = psutil.disk_io_counters()
            net_io = psutil.net_io_counters()
            
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time
            
            load_avg = psutil.getloadavg() if hasattr(psutil, 'getloadavg') else (0, 0, 0)
            
            return {
                'cpu_percent_total': psutil.cpu_percent(interval=0),
                'cpu_percent_per_core': cpu_percent,
                'cpu_count': psutil.cpu_count(),
                'cpu_count_logical': psutil.cpu_count(logical=True),
                'memory_total': memory.total,
                'memory_available': memory.available,
                'memory_used': memory.used,
                'memory_percent': memory.percent,
                'swap_total': swap.total,
                'swap_used': swap.used,
                'swap_percent': swap.percent,
                'disk_read_bytes': disk_io.read_bytes if disk_io else 0,
                'disk_write_bytes': disk_io.write_bytes if disk_io else 0,
                'disk_read_count': disk_io.read_count if disk_io else 0,
                'disk_write_count': disk_io.write_count if disk_io else 0,
                'net_bytes_sent': net_io.bytes_sent if net_io else 0,
                'net_bytes_recv': net_io.bytes_recv if net_io else 0,
                'uptime': str(uptime).split('.')[0],
                'boot_time': boot_time.strftime('%Y-%m-%d %H:%M:%S'),
                'process_count': len(psutil.pids()),
                'load_average': load_avg
            }
        except Exception as e:
            print(f"Error getting system info: {e}")
            return {}
    
    @staticmethod
    def format_bytes(bytes_value):
        """Format bytes to human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.2f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.2f} PB"
    
    @staticmethod
    def format_time(seconds):
        """Format seconds to human-readable time"""
        hours, remainder = divmod(int(seconds), 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"
