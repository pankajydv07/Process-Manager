"""
Process detail window showing comprehensive information about a process
"""
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTextEdit, QPushButton, QTabWidget, QWidget,
                             QTableWidget, QTableWidgetItem, QGroupBox,
                             QGridLayout, QMessageBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from core.system_stats import SystemStats
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from collections import deque


class ProcessDetailWindow(QDialog):
    """Dialog showing detailed process information"""
    
    def __init__(self, pid, process_monitor, parent=None):
        super().__init__(parent)
        self.pid = pid
        self.process_monitor = process_monitor
        self.system_stats = SystemStats()
        
        # History data for graphs (last 60 data points)
        self.cpu_history = deque(maxlen=60)
        self.memory_history = deque(maxlen=60)
        self.io_read_history = deque(maxlen=60)
        self.io_write_history = deque(maxlen=60)
        
        self.setWindowTitle(f"Process Details - PID {pid}")
        self.setMinimumSize(800, 600)
        
        self.init_ui()
        
        # Auto-refresh timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_details)
        self.timer.start(2000)  # Update every 2 seconds
        
        # Initial update
        self.update_details()
    
    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout()
        
        # Tab widget
        tabs = QTabWidget()
        
        # Basic info tab
        basic_tab = self.create_basic_tab()
        tabs.addTab(basic_tab, "Basic Info")
        
        # Resources tab with graphs
        resources_tab = self.create_resources_tab()
        tabs.addTab(resources_tab, "Resources")
        
        # I/O tab
        io_tab = self.create_io_tab()
        tabs.addTab(io_tab, "I/O Statistics")
        
        # Advanced tab
        advanced_tab = self.create_advanced_tab()
        tabs.addTab(advanced_tab, "Advanced")
        
        layout.addWidget(tabs)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.refresh_button = QPushButton("Refresh Now")
        self.refresh_button.clicked.connect(self.update_details)
        button_layout.addWidget(self.refresh_button)
        
        button_layout.addStretch()
        
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def create_basic_tab(self):
        """Create basic information tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Process info group
        info_group = QGroupBox("Process Information")
        info_layout = QGridLayout()
        
        info_layout.addWidget(QLabel("PID:"), 0, 0)
        self.pid_label = QLabel()
        info_layout.addWidget(self.pid_label, 0, 1)
        
        info_layout.addWidget(QLabel("Name:"), 1, 0)
        self.name_label = QLabel()
        info_layout.addWidget(self.name_label, 1, 1)
        
        info_layout.addWidget(QLabel("Status:"), 2, 0)
        self.status_label = QLabel()
        info_layout.addWidget(self.status_label, 2, 1)
        
        info_layout.addWidget(QLabel("User:"), 3, 0)
        self.user_label = QLabel()
        info_layout.addWidget(self.user_label, 3, 1)
        
        info_layout.addWidget(QLabel("Parent PID:"), 4, 0)
        self.ppid_label = QLabel()
        info_layout.addWidget(self.ppid_label, 4, 1)
        
        info_layout.addWidget(QLabel("Priority (Nice):"), 5, 0)
        self.nice_label = QLabel()
        info_layout.addWidget(self.nice_label, 5, 1)
        
        info_layout.addWidget(QLabel("Threads:"), 6, 0)
        self.threads_label = QLabel()
        info_layout.addWidget(self.threads_label, 6, 1)
        
        info_layout.addWidget(QLabel("Classification:"), 7, 0)
        self.classification_label = QLabel()
        info_layout.addWidget(self.classification_label, 7, 1)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Executable info
        exe_group = QGroupBox("Executable Information")
        exe_layout = QVBoxLayout()
        
        self.exe_label = QLabel()
        self.exe_label.setWordWrap(True)
        exe_layout.addWidget(self.exe_label)
        
        self.cwd_label = QLabel()
        self.cwd_label.setWordWrap(True)
        exe_layout.addWidget(self.cwd_label)
        
        exe_group.setLayout(exe_layout)
        layout.addWidget(exe_group)
        
        # Command line
        cmd_group = QGroupBox("Command Line")
        cmd_layout = QVBoxLayout()
        
        self.cmdline_text = QTextEdit()
        self.cmdline_text.setReadOnly(True)
        self.cmdline_text.setMaximumHeight(100)
        cmd_layout.addWidget(self.cmdline_text)
        
        cmd_group.setLayout(cmd_layout)
        layout.addWidget(cmd_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_resources_tab(self):
        """Create resources tab with graphs"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Current stats
        stats_group = QGroupBox("Current Resource Usage")
        stats_layout = QGridLayout()
        
        stats_layout.addWidget(QLabel("CPU:"), 0, 0)
        self.cpu_label = QLabel()
        stats_layout.addWidget(self.cpu_label, 0, 1)
        
        stats_layout.addWidget(QLabel("Memory:"), 1, 0)
        self.memory_label = QLabel()
        stats_layout.addWidget(self.memory_label, 1, 1)
        
        stats_layout.addWidget(QLabel("CPU Time (User):"), 2, 0)
        self.cpu_user_label = QLabel()
        stats_layout.addWidget(self.cpu_user_label, 2, 1)
        
        stats_layout.addWidget(QLabel("CPU Time (System):"), 3, 0)
        self.cpu_system_label = QLabel()
        stats_layout.addWidget(self.cpu_system_label, 3, 1)
        
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # Graphs
        self.figure = Figure(figsize=(8, 6), facecolor='white')
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        # Create subplots
        self.cpu_ax = self.figure.add_subplot(2, 1, 1)
        self.memory_ax = self.figure.add_subplot(2, 1, 2)
        
        self.cpu_ax.set_title('CPU Usage (%)', fontsize=10, fontweight='bold')
        self.cpu_ax.set_ylim(0, 100)
        self.cpu_ax.set_xlim(0, 60)
        self.cpu_ax.grid(True, alpha=0.3)
        self.cpu_ax.set_facecolor('#f9f9f9')
        
        self.memory_ax.set_title('Memory Usage (%)', fontsize=10, fontweight='bold')
        self.memory_ax.set_ylim(0, 100)
        self.memory_ax.set_xlim(0, 60)
        self.memory_ax.grid(True, alpha=0.3)
        self.memory_ax.set_facecolor('#f9f9f9')
        
        self.figure.tight_layout(pad=2.0)
        
        widget.setLayout(layout)
        return widget
    
    def create_io_tab(self):
        """Create I/O statistics tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Current I/O stats
        io_group = QGroupBox("I/O Statistics")
        io_layout = QGridLayout()
        
        io_layout.addWidget(QLabel("Read Bytes:"), 0, 0)
        self.io_read_bytes_label = QLabel()
        io_layout.addWidget(self.io_read_bytes_label, 0, 1)
        
        io_layout.addWidget(QLabel("Write Bytes:"), 1, 0)
        self.io_write_bytes_label = QLabel()
        io_layout.addWidget(self.io_write_bytes_label, 1, 1)
        
        io_layout.addWidget(QLabel("Read Rate:"), 2, 0)
        self.io_read_rate_label = QLabel()
        io_layout.addWidget(self.io_read_rate_label, 2, 1)
        
        io_layout.addWidget(QLabel("Write Rate:"), 3, 0)
        self.io_write_rate_label = QLabel()
        io_layout.addWidget(self.io_write_rate_label, 3, 1)
        
        io_group.setLayout(io_layout)
        layout.addWidget(io_group)
        
        # I/O graph
        self.io_figure = Figure(figsize=(8, 4), facecolor='white')
        self.io_canvas = FigureCanvas(self.io_figure)
        layout.addWidget(self.io_canvas)
        
        self.io_ax = self.io_figure.add_subplot(1, 1, 1)
        self.io_ax.set_title('I/O Total (MB)', fontsize=10, fontweight='bold')
        self.io_ax.set_xlim(0, 60)
        self.io_ax.grid(True, alpha=0.3)
        self.io_ax.set_facecolor('#f9f9f9')
        
        self.io_figure.tight_layout(pad=2.0)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_advanced_tab(self):
        """Create advanced information tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Open files
        files_group = QGroupBox("Open Files")
        files_layout = QVBoxLayout()
        
        self.files_text = QTextEdit()
        self.files_text.setReadOnly(True)
        self.files_text.setMaximumHeight(150)
        files_layout.addWidget(self.files_text)
        
        files_group.setLayout(files_layout)
        layout.addWidget(files_group)
        
        # Connections
        conn_group = QGroupBox("Network Connections")
        conn_layout = QVBoxLayout()
        
        self.connections_text = QTextEdit()
        self.connections_text.setReadOnly(True)
        self.connections_text.setMaximumHeight(150)
        conn_layout.addWidget(self.connections_text)
        
        conn_group.setLayout(conn_layout)
        layout.addWidget(conn_group)
        
        # Children processes
        children_group = QGroupBox("Child Processes")
        children_layout = QVBoxLayout()
        
        self.children_label = QLabel()
        children_layout.addWidget(self.children_label)
        
        children_group.setLayout(children_layout)
        layout.addWidget(children_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def update_details(self):
        """Update all process details"""
        details = self.process_monitor.get_process_details(self.pid)
        
        if 'error' in details:
            QMessageBox.warning(self, "Process Error", 
                              f"Cannot access process {self.pid}: {details['error']}")
            self.timer.stop()
            return
        
        basic_info = details.get('basic_info', {})
        
        # Update basic info
        self.pid_label.setText(str(basic_info.get('pid', 'N/A')))
        self.name_label.setText(basic_info.get('name', 'N/A'))
        self.status_label.setText(basic_info.get('status', 'N/A'))
        self.user_label.setText(basic_info.get('username', 'N/A'))
        self.ppid_label.setText(str(basic_info.get('ppid', 'N/A')))
        self.nice_label.setText(str(basic_info.get('nice', 'N/A')))
        self.threads_label.setText(str(basic_info.get('num_threads', 'N/A')))
        self.classification_label.setText(details.get('classification', 'Unknown'))
        
        self.exe_label.setText(f"Executable: {basic_info.get('exe', 'N/A')}")
        self.cwd_label.setText(f"Working Directory: {basic_info.get('cwd', 'N/A')}")
        
        cmdline = basic_info.get('cmdline', [])
        self.cmdline_text.setText(' '.join(cmdline) if cmdline else 'N/A')
        
        # Update resource stats
        cpu_percent = basic_info.get('cpu_percent', 0) or 0
        memory_percent = basic_info.get('memory_percent', 0) or 0
        memory_info = basic_info.get('memory_info', {})
        
        self.cpu_label.setText(f"{cpu_percent:.1f}%")
        
        if memory_info:
            rss_mb = memory_info.rss / (1024 * 1024)
            vms_mb = memory_info.vms / (1024 * 1024)
            self.memory_label.setText(f"{memory_percent:.1f}% (RSS: {rss_mb:.1f} MB, VMS: {vms_mb:.1f} MB)")
        else:
            self.memory_label.setText(f"{memory_percent:.1f}%")
        
        cpu_times = details.get('cpu_times', {})
        self.cpu_user_label.setText(f"{cpu_times.get('user', 0):.2f}s")
        self.cpu_system_label.setText(f"{cpu_times.get('system', 0):.2f}s")
        
        # Update history for graphs
        self.cpu_history.append(cpu_percent)
        self.memory_history.append(memory_percent)
        
        # Update graphs
        self.update_graphs()
        
        # Update I/O stats
        io_counters = basic_info.get('io_counters')
        if io_counters:
            read_bytes = io_counters.read_bytes
            write_bytes = io_counters.write_bytes
            
            self.io_read_bytes_label.setText(self.system_stats.format_bytes(read_bytes))
            self.io_write_bytes_label.setText(self.system_stats.format_bytes(write_bytes))
            
            # Calculate rates (simplified)
            io_throughput = details.get('io_throughput', 0)
            self.io_read_rate_label.setText(self.system_stats.format_bytes(io_throughput / 2) + '/s')
            self.io_write_rate_label.setText(self.system_stats.format_bytes(io_throughput / 2) + '/s')
            
            # Update I/O history
            read_mb = (read_bytes / (1024 * 1024))
            write_mb = (write_bytes / (1024 * 1024))
            self.io_read_history.append(read_mb)
            self.io_write_history.append(write_mb)
            
            self.update_io_graph()
        else:
            self.io_read_bytes_label.setText("N/A")
            self.io_write_bytes_label.setText("N/A")
            self.io_read_rate_label.setText("N/A")
            self.io_write_rate_label.setText("N/A")
        
        # Update advanced info
        open_files = basic_info.get('open_files', [])
        if open_files:
            files_text = '\n'.join([f.path for f in open_files[:20]])  # Limit to 20
            if len(open_files) > 20:
                files_text += f"\n... and {len(open_files) - 20} more"
            self.files_text.setText(files_text)
        else:
            self.files_text.setText("No open files or access denied")
        
        connections = basic_info.get('connections', [])
        if connections:
            conn_text = '\n'.join([
                f"{conn.laddr.ip}:{conn.laddr.port} -> {conn.raddr.ip}:{conn.raddr.port if conn.raddr else 'N/A'} ({conn.status})"
                for conn in connections[:20]
            ])
            if len(connections) > 20:
                conn_text += f"\n... and {len(connections) - 20} more"
            self.connections_text.setText(conn_text)
        else:
            self.connections_text.setText("No network connections")
        
        children = details.get('children', [])
        self.children_label.setText(f"Child PIDs: {', '.join(map(str, children)) if children else 'None'}")
    
    def update_graphs(self):
        """Update CPU and memory graphs"""
        self.cpu_ax.clear()
        self.memory_ax.clear()
        
        self.cpu_ax.set_title('CPU Usage (%)')
        self.cpu_ax.set_ylim(0, 100)
        self.cpu_ax.set_xlim(0, 60)
        self.cpu_ax.set_xlabel('Time (seconds)')
        self.cpu_ax.set_ylabel('CPU %')
        self.cpu_ax.grid(True, alpha=0.3)
        
        self.memory_ax.set_title('Memory Usage (%)')
        self.memory_ax.set_ylim(0, 100)
        self.memory_ax.set_xlim(0, 60)
        self.memory_ax.set_xlabel('Time (seconds)')
        self.memory_ax.set_ylabel('Memory %')
        self.memory_ax.grid(True, alpha=0.3)
        
        if self.cpu_history:
            self.cpu_ax.plot(list(range(len(self.cpu_history))), list(self.cpu_history), 'b-', linewidth=2)
            self.cpu_ax.fill_between(range(len(self.cpu_history)), list(self.cpu_history), alpha=0.3)
        
        if self.memory_history:
            self.memory_ax.plot(list(range(len(self.memory_history))), list(self.memory_history), 'g-', linewidth=2)
            self.memory_ax.fill_between(range(len(self.memory_history)), list(self.memory_history), alpha=0.3)
        
        self.figure.tight_layout()
        self.canvas.draw()
    
    def update_io_graph(self):
        """Update I/O throughput graph"""
        self.io_ax.clear()
        self.io_ax.set_title('I/O Total (MB)')
        self.io_ax.set_xlim(0, 60)
        self.io_ax.set_xlabel('Time (seconds)')
        self.io_ax.set_ylabel('MB')
        self.io_ax.grid(True, alpha=0.3)
        
        if self.io_read_history and self.io_write_history:
            x_data = list(range(len(self.io_read_history)))
            self.io_ax.plot(x_data, list(self.io_read_history), 'b-', linewidth=2, label='Read (MB)')
            self.io_ax.plot(x_data, list(self.io_write_history), 'r-', linewidth=2, label='Write (MB)')
            self.io_ax.legend(loc='upper left')
            
            # Auto-scale y-axis based on data
            max_io = max(max(self.io_read_history, default=0), max(self.io_write_history, default=0))
            if max_io > 0:
                self.io_ax.set_ylim(0, max_io * 1.1)
        
        self.io_figure.tight_layout()
        self.io_canvas.draw()
    
    def closeEvent(self, event):
        """Handle window close"""
        self.timer.stop()
        event.accept()
