"""
System overview dashboard widget
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QProgressBar, QGroupBox, QGridLayout)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from core.system_stats import SystemStats


class SystemOverview(QWidget):
    """System overview dashboard showing CPU, memory, disk, network stats"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.system_stats = SystemStats()
        self.init_ui()
        
        # Setup auto-refresh timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(2000)  # Update every 2 seconds
        
        # Initial update
        self.update_stats()
    
    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("System Overview")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # CPU Section
        cpu_group = self.create_cpu_section()
        layout.addWidget(cpu_group)
        
        # Memory Section
        memory_group = self.create_memory_section()
        layout.addWidget(memory_group)
        
        # Disk I/O Section
        disk_group = self.create_disk_section()
        layout.addWidget(disk_group)
        
        # Network Section
        network_group = self.create_network_section()
        layout.addWidget(network_group)
        
        # System Info Section
        info_group = self.create_info_section()
        layout.addWidget(info_group)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def create_cpu_section(self):
        """Create CPU information section"""
        group = QGroupBox("CPU")
        layout = QVBoxLayout()
        
        # Total CPU
        self.cpu_total_label = QLabel("Total: 0%")
        self.cpu_total_bar = QProgressBar()
        self.cpu_total_bar.setMaximum(100)
        layout.addWidget(self.cpu_total_label)
        layout.addWidget(self.cpu_total_bar)
        
        # Per-core CPU (will be added dynamically)
        self.cpu_core_widgets = []
        self.cpu_cores_layout = QVBoxLayout()
        layout.addLayout(self.cpu_cores_layout)
        
        group.setLayout(layout)
        return group
    
    def create_memory_section(self):
        """Create memory information section"""
        group = QGroupBox("Memory")
        layout = QVBoxLayout()
        
        # RAM
        self.memory_label = QLabel("RAM: 0 / 0 GB (0%)")
        self.memory_bar = QProgressBar()
        self.memory_bar.setMaximum(100)
        layout.addWidget(self.memory_label)
        layout.addWidget(self.memory_bar)
        
        # Swap
        self.swap_label = QLabel("Swap: 0 / 0 GB (0%)")
        self.swap_bar = QProgressBar()
        self.swap_bar.setMaximum(100)
        layout.addWidget(self.swap_label)
        layout.addWidget(self.swap_bar)
        
        group.setLayout(layout)
        return group
    
    def create_disk_section(self):
        """Create disk I/O section"""
        group = QGroupBox("Disk I/O")
        layout = QGridLayout()
        
        layout.addWidget(QLabel("Read:"), 0, 0)
        self.disk_read_label = QLabel("0 B")
        layout.addWidget(self.disk_read_label, 0, 1)
        
        layout.addWidget(QLabel("Write:"), 1, 0)
        self.disk_write_label = QLabel("0 B")
        layout.addWidget(self.disk_write_label, 1, 1)
        
        layout.addWidget(QLabel("Read Ops:"), 2, 0)
        self.disk_read_count_label = QLabel("0")
        layout.addWidget(self.disk_read_count_label, 2, 1)
        
        layout.addWidget(QLabel("Write Ops:"), 3, 0)
        self.disk_write_count_label = QLabel("0")
        layout.addWidget(self.disk_write_count_label, 3, 1)
        
        group.setLayout(layout)
        return group
    
    def create_network_section(self):
        """Create network I/O section"""
        group = QGroupBox("Network")
        layout = QGridLayout()
        
        layout.addWidget(QLabel("Sent:"), 0, 0)
        self.net_sent_label = QLabel("0 B")
        layout.addWidget(self.net_sent_label, 0, 1)
        
        layout.addWidget(QLabel("Received:"), 1, 0)
        self.net_recv_label = QLabel("0 B")
        layout.addWidget(self.net_recv_label, 1, 1)
        
        group.setLayout(layout)
        return group
    
    def create_info_section(self):
        """Create system info section"""
        group = QGroupBox("System Info")
        layout = QGridLayout()
        
        layout.addWidget(QLabel("Uptime:"), 0, 0)
        self.uptime_label = QLabel("0:00:00")
        layout.addWidget(self.uptime_label, 0, 1)
        
        layout.addWidget(QLabel("Processes:"), 1, 0)
        self.process_count_label = QLabel("0")
        layout.addWidget(self.process_count_label, 1, 1)
        
        layout.addWidget(QLabel("Load Avg:"), 2, 0)
        self.load_avg_label = QLabel("0.00, 0.00, 0.00")
        layout.addWidget(self.load_avg_label, 2, 1)
        
        group.setLayout(layout)
        return group
    
    def update_stats(self):
        """Update all statistics"""
        stats = self.system_stats.get_system_info()
        
        if not stats:
            return
        
        # Update CPU
        cpu_total = stats.get('cpu_percent_total', 0)
        self.cpu_total_label.setText(f"Total: {cpu_total:.1f}%")
        self.cpu_total_bar.setValue(int(cpu_total))
        
        # Update CPU cores
        cpu_per_core = stats.get('cpu_percent_per_core', [])
        self.update_cpu_cores(cpu_per_core)
        
        # Update Memory
        mem_total = stats.get('memory_total', 0) / (1024**3)  # Convert to GB
        mem_used = stats.get('memory_used', 0) / (1024**3)
        mem_percent = stats.get('memory_percent', 0)
        self.memory_label.setText(f"RAM: {mem_used:.2f} / {mem_total:.2f} GB ({mem_percent:.1f}%)")
        self.memory_bar.setValue(int(mem_percent))
        
        # Update Swap
        swap_total = stats.get('swap_total', 0) / (1024**3)
        swap_used = stats.get('swap_used', 0) / (1024**3)
        swap_percent = stats.get('swap_percent', 0)
        self.swap_label.setText(f"Swap: {swap_used:.2f} / {swap_total:.2f} GB ({swap_percent:.1f}%)")
        self.swap_bar.setValue(int(swap_percent))
        
        # Update Disk I/O
        disk_read = stats.get('disk_read_bytes', 0)
        disk_write = stats.get('disk_write_bytes', 0)
        self.disk_read_label.setText(self.system_stats.format_bytes(disk_read))
        self.disk_write_label.setText(self.system_stats.format_bytes(disk_write))
        self.disk_read_count_label.setText(str(stats.get('disk_read_count', 0)))
        self.disk_write_count_label.setText(str(stats.get('disk_write_count', 0)))
        
        # Update Network
        net_sent = stats.get('net_bytes_sent', 0)
        net_recv = stats.get('net_bytes_recv', 0)
        self.net_sent_label.setText(self.system_stats.format_bytes(net_sent))
        self.net_recv_label.setText(self.system_stats.format_bytes(net_recv))
        
        # Update System Info
        self.uptime_label.setText(stats.get('uptime', '0:00:00'))
        self.process_count_label.setText(str(stats.get('process_count', 0)))
        load_avg = stats.get('load_average', (0, 0, 0))
        self.load_avg_label.setText(f"{load_avg[0]:.2f}, {load_avg[1]:.2f}, {load_avg[2]:.2f}")
    
    def update_cpu_cores(self, cpu_per_core):
        """Update per-core CPU display"""
        # Create widgets if needed
        while len(self.cpu_core_widgets) < len(cpu_per_core):
            core_num = len(self.cpu_core_widgets)
            label = QLabel(f"Core {core_num}: 0%")
            bar = QProgressBar()
            bar.setMaximum(100)
            bar.setMaximumHeight(15)
            
            self.cpu_cores_layout.addWidget(label)
            self.cpu_cores_layout.addWidget(bar)
            
            self.cpu_core_widgets.append({'label': label, 'bar': bar})
        
        # Update values
        for i, cpu_percent in enumerate(cpu_per_core):
            if i < len(self.cpu_core_widgets):
                widgets = self.cpu_core_widgets[i]
                widgets['label'].setText(f"Core {i}: {cpu_percent:.1f}%")
                widgets['bar'].setValue(int(cpu_percent))
    
    def stop_updates(self):
        """Stop the update timer"""
        self.timer.stop()
