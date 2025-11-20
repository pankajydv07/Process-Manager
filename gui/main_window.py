"""
Main window for the Process Manager application
"""
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLineEdit, QLabel, QComboBox,
                             QFileDialog, QMessageBox, QSplitter, QAction,
                             QMenuBar, QStatusBar)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QIcon
from core.process_monitor import ProcessMonitor
from gui.process_table import ProcessTable
from gui.detail_window import ProcessDetailWindow
from gui.system_overview import SystemOverview
from utils.config import Config
from utils.export import DataExporter


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.process_monitor = ProcessMonitor()
        self.config = Config()
        self.data_exporter = DataExporter()
        
        self.setWindowTitle("Process Manager - CPU/I/O Bound Classification")
        self.setGeometry(100, 100, 1400, 800)
        
        self.init_ui()
        self.setup_menu()
        self.setup_statusbar()
        
        # Auto-refresh timer
        refresh_interval = self.config.get('refresh_interval', 2) * 1000
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_processes)
        self.timer.start(refresh_interval)
        
        # Initial refresh
        self.refresh_processes()
    
    def init_ui(self):
        """Initialize the user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout()
        
        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Horizontal)
        
        # Left panel - Process list
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Right panel - System overview
        self.system_overview = SystemOverview()
        splitter.addWidget(self.system_overview)
        
        # Set initial sizes (70% left, 30% right)
        splitter.setSizes([1000, 400])
        
        main_layout.addWidget(splitter)
        central_widget.setLayout(main_layout)
    
    def create_left_panel(self):
        """Create left panel with process table and controls"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Control panel
        control_layout = self.create_control_panel()
        layout.addLayout(control_layout)
        
        # Process table
        self.process_table = ProcessTable(self.process_monitor)
        self.process_table.process_selected.connect(self.show_process_details)
        layout.addWidget(self.process_table)
        
        # Status info
        status_layout = QHBoxLayout()
        self.process_count_label = QLabel("Total Processes: 0")
        status_layout.addWidget(self.process_count_label)
        status_layout.addStretch()
        
        self.classification_summary = QLabel()
        status_layout.addWidget(self.classification_summary)
        
        layout.addLayout(status_layout)
        
        widget.setLayout(layout)
        return widget
    
    def create_control_panel(self):
        """Create control panel with search and filter options"""
        layout = QHBoxLayout()
        
        # Search box
        search_label = QLabel("Search:")
        layout.addWidget(search_label)
        
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Filter by name, PID, user...")
        self.search_box.textChanged.connect(self.on_search_changed)
        layout.addWidget(self.search_box)
        
        # Filter by classification
        filter_label = QLabel("Filter:")
        layout.addWidget(filter_label)
        
        self.classification_filter = QComboBox()
        self.classification_filter.addItems([
            'All', 'CPU-Bound', 'I/O-Bound', 'Mixed', 'Idle'
        ])
        self.classification_filter.currentTextChanged.connect(self.refresh_processes)
        layout.addWidget(self.classification_filter)
        
        # Refresh interval
        interval_label = QLabel("Refresh:")
        layout.addWidget(interval_label)
        
        self.interval_combo = QComboBox()
        self.interval_combo.addItems(['1s', '2s', '5s', '10s'])
        self.interval_combo.setCurrentText(f"{self.config.get('refresh_interval', 2)}s")
        self.interval_combo.currentTextChanged.connect(self.on_interval_changed)
        layout.addWidget(self.interval_combo)
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh_processes)
        layout.addWidget(refresh_btn)
        
        # Export button
        export_btn = QPushButton("💾 Export")
        export_btn.clicked.connect(self.export_data)
        layout.addWidget(export_btn)
        
        return layout
    
    def setup_menu(self):
        """Setup menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        export_csv_action = QAction("Export to CSV", self)
        export_csv_action.triggered.connect(lambda: self.export_data('csv'))
        file_menu.addAction(export_csv_action)
        
        export_json_action = QAction("Export to JSON", self)
        export_json_action.triggered.connect(lambda: self.export_data('json'))
        file_menu.addAction(export_json_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # View menu
        view_menu = menubar.addMenu("View")
        
        toggle_overview_action = QAction("Toggle System Overview", self)
        toggle_overview_action.triggered.connect(self.toggle_system_overview)
        view_menu.addAction(toggle_overview_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_statusbar(self):
        """Setup status bar"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        self.statusbar.showMessage("Ready")
    
    def refresh_processes(self):
        """Refresh process list"""
        try:
            # Get all processes
            all_processes = self.process_monitor.get_all_processes()
            
            # Apply classification filter
            filter_text = self.classification_filter.currentText()
            if filter_text != 'All':
                filtered_processes = [
                    p for p in all_processes 
                    if p['classification'] == filter_text
                ]
            else:
                filtered_processes = all_processes
            
            # Update table
            self.process_table.update_processes(filtered_processes)
            
            # Update counts
            self.process_count_label.setText(f"Total Processes: {len(all_processes)}")
            
            # Update classification summary
            cpu_bound = sum(1 for p in all_processes if p['classification'] == 'CPU-Bound')
            io_bound = sum(1 for p in all_processes if p['classification'] == 'I/O-Bound')
            mixed = sum(1 for p in all_processes if p['classification'] == 'Mixed')
            idle = sum(1 for p in all_processes if p['classification'] == 'Idle')
            
            self.classification_summary.setText(
                f"🔴 CPU: {cpu_bound} | 🔵 I/O: {io_bound} | 🟢 Mixed: {mixed} | ⚪ Idle: {idle}"
            )
            
            # Clean up old process data
            self.process_monitor.cleanup()
            
            self.statusbar.showMessage(f"Last updated: {self.get_current_time()}", 3000)
            
        except Exception as e:
            self.statusbar.showMessage(f"Error refreshing processes: {str(e)}", 5000)
    
    def on_search_changed(self, text):
        """Handle search text change"""
        self.process_table.filter_processes(text)
    
    def on_interval_changed(self, text):
        """Handle refresh interval change"""
        interval = int(text.rstrip('s'))
        self.config.set('refresh_interval', interval)
        self.timer.setInterval(interval * 1000)
    
    def show_process_details(self, pid):
        """Show detailed process information"""
        try:
            detail_window = ProcessDetailWindow(pid, self.process_monitor, self)
            detail_window.exec_()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to show process details: {str(e)}")
    
    def export_data(self, format_type=None):
        """Export process data"""
        # Get current processes
        processes = self.process_monitor.get_all_processes()
        
        if not processes:
            QMessageBox.warning(self, "No Data", "No process data to export")
            return
        
        # Prepare data for export
        export_data = []
        for proc in processes:
            export_data.append({
                'PID': proc['pid'],
                'Name': proc['name'],
                'User': proc['username'],
                'Status': proc['status'],
                'CPU %': f"{proc['cpu_percent']:.2f}",
                'Memory %': f"{proc['memory_percent']:.2f}",
                'Memory RSS (MB)': f"{proc['memory_rss'] / (1024*1024):.2f}",
                'Threads': proc['num_threads'],
                'I/O Read Rate (B/s)': f"{proc['io_read_rate']:.0f}",
                'I/O Write Rate (B/s)': f"{proc['io_write_rate']:.0f}",
                'Classification': proc['classification'],
                'Running Time': proc['running_time'],
                'PPID': proc['ppid'],
                'Nice': proc['nice']
            })
        
        # Determine format
        if format_type is None:
            format_type = 'csv'  # Default
        
        # Get filename
        if format_type == 'csv':
            filename, _ = QFileDialog.getSaveFileName(
                self, "Export to CSV", "processes.csv", "CSV Files (*.csv)"
            )
            if filename:
                if self.data_exporter.export_to_csv(export_data, filename):
                    QMessageBox.information(self, "Success", f"Data exported to {filename}")
                else:
                    QMessageBox.critical(self, "Error", "Failed to export data")
        
        elif format_type == 'json':
            filename, _ = QFileDialog.getSaveFileName(
                self, "Export to JSON", "processes.json", "JSON Files (*.json)"
            )
            if filename:
                if self.data_exporter.export_to_json(export_data, filename):
                    QMessageBox.information(self, "Success", f"Data exported to {filename}")
                else:
                    QMessageBox.critical(self, "Error", "Failed to export data")
    
    def toggle_system_overview(self):
        """Toggle system overview visibility"""
        self.system_overview.setVisible(not self.system_overview.isVisible())
    
    def show_about(self):
        """Show about dialog"""
        about_text = """
        <h2>Process Manager</h2>
        <p>Version 1.0</p>
        <p>A comprehensive process monitoring tool with CPU-bound/I/O-bound classification.</p>
        <p><b>Features:</b></p>
        <ul>
            <li>Real-time process monitoring</li>
            <li>CPU-bound and I/O-bound classification</li>
            <li>Process management (kill, suspend, resume, priority)</li>
            <li>System resource overview</li>
            <li>Historical graphs</li>
            <li>Export to CSV/JSON</li>
        </ul>
        <p>Built with Python, PyQt5, and psutil</p>
        """
        QMessageBox.about(self, "About Process Manager", about_text)
    
    def get_current_time(self):
        """Get current time as string"""
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
    
    def closeEvent(self, event):
        """Handle application close"""
        # Stop timers
        self.timer.stop()
        self.system_overview.stop_updates()
        
        # Cleanup
        self.process_monitor.cleanup()
        
        event.accept()
