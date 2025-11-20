"""
Process table widget for displaying process list
"""
from PyQt5.QtWidgets import (QTableWidget, QTableWidgetItem, QHeaderView, 
                             QMenu, QMessageBox, QInputDialog, QAbstractItemView)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QBrush
from core.system_stats import SystemStats


class ProcessTable(QTableWidget):
    """Table widget for displaying process information"""
    
    process_selected = pyqtSignal(int)  # Signal emitted when process is selected
    
    # Column definitions
    COLUMNS = [
        'PID', 'Name', 'User', 'CPU %', 'Memory %', 'Memory (MB)',
        'Status', 'Threads', 'I/O Read/s', 'I/O Write/s', 
        'Classification', 'Running Time', 'PPID', 'Nice'
    ]
    
    def __init__(self, process_monitor, parent=None):
        super().__init__(parent)
        self.process_monitor = process_monitor
        self.system_stats = SystemStats()
        self.processes_data = []
        self.sort_column = 3  # Default sort by CPU
        self.sort_order = Qt.DescendingOrder
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the table UI"""
        self.setColumnCount(len(self.COLUMNS))
        self.setHorizontalHeaderLabels(self.COLUMNS)
        
        # Table settings
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.setSortingEnabled(False)  # We'll handle sorting manually
        
        # Header settings
        header = self.horizontalHeader()
        header.setSectionsClickable(True)
        header.sectionClicked.connect(self.on_header_clicked)
        header.setStretchLastSection(True)
        
        # Adjust column widths
        for i, col in enumerate(self.COLUMNS):
            if col in ['PID', 'PPID', 'Nice', 'Threads']:
                self.setColumnWidth(i, 70)
            elif col in ['CPU %', 'Memory %', 'Status']:
                self.setColumnWidth(i, 80)
            elif col in ['I/O Read/s', 'I/O Write/s']:
                self.setColumnWidth(i, 100)
            elif col == 'Classification':
                self.setColumnWidth(i, 110)
            elif col == 'Running Time':
                self.setColumnWidth(i, 120)
            else:
                self.setColumnWidth(i, 150)
        
        # Context menu
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        
        # Double-click to show details
        self.doubleClicked.connect(self.on_double_click)
    
    def update_processes(self, processes):
        """Update the table with new process data"""
        self.processes_data = processes
        
        # Sort processes
        self.sort_processes()
        
        # Update table
        self.setRowCount(len(processes))
        
        for row, proc in enumerate(processes):
            # PID
            self.setItem(row, 0, self.create_item(str(proc['pid'])))
            
            # Name
            self.setItem(row, 1, self.create_item(proc['name']))
            
            # User
            self.setItem(row, 2, self.create_item(proc['username']))
            
            # CPU %
            cpu_item = self.create_item(f"{proc['cpu_percent']:.1f}")
            if proc['cpu_percent'] > 50:
                cpu_item.setBackground(QBrush(QColor(255, 200, 200)))
            self.setItem(row, 3, cpu_item)
            
            # Memory %
            mem_item = self.create_item(f"{proc['memory_percent']:.1f}")
            if proc['memory_percent'] > 50:
                mem_item.setBackground(QBrush(QColor(255, 200, 200)))
            self.setItem(row, 4, mem_item)
            
            # Memory (MB)
            mem_mb = proc['memory_rss'] / (1024 * 1024)
            self.setItem(row, 5, self.create_item(f"{mem_mb:.1f}"))
            
            # Status
            self.setItem(row, 6, self.create_item(proc['status']))
            
            # Threads
            self.setItem(row, 7, self.create_item(str(proc['num_threads'])))
            
            # I/O Read/s
            io_read = self.system_stats.format_bytes(proc['io_read_rate'])
            self.setItem(row, 8, self.create_item(io_read + '/s'))
            
            # I/O Write/s
            io_write = self.system_stats.format_bytes(proc['io_write_rate'])
            self.setItem(row, 9, self.create_item(io_write + '/s'))
            
            # Classification
            classification = proc['classification']
            class_item = self.create_item(classification)
            class_item.setBackground(QBrush(QColor(proc['classification_color'])))
            self.setItem(row, 10, class_item)
            
            # Running Time
            self.setItem(row, 11, self.create_item(proc['running_time']))
            
            # PPID
            self.setItem(row, 12, self.create_item(str(proc['ppid'])))
            
            # Nice
            self.setItem(row, 13, self.create_item(str(proc['nice'])))
    
    def create_item(self, text):
        """Create a table item with centered alignment"""
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignCenter)
        return item
    
    def sort_processes(self):
        """Sort processes based on current sort column and order"""
        if not self.processes_data:
            return
        
        # Map column index to process data key
        sort_keys = {
            0: 'pid', 1: 'name', 2: 'username', 3: 'cpu_percent',
            4: 'memory_percent', 5: 'memory_rss', 6: 'status',
            7: 'num_threads', 8: 'io_read_rate', 9: 'io_write_rate',
            10: 'classification', 11: 'running_time', 12: 'ppid', 13: 'nice'
        }
        
        sort_key = sort_keys.get(self.sort_column, 'cpu_percent')
        reverse = (self.sort_order == Qt.DescendingOrder)
        
        try:
            self.processes_data.sort(
                key=lambda x: x.get(sort_key, 0) or 0,
                reverse=reverse
            )
        except Exception as e:
            print(f"Sort error: {e}")
    
    def on_header_clicked(self, logical_index):
        """Handle header click for sorting"""
        if logical_index == self.sort_column:
            # Toggle sort order
            self.sort_order = (Qt.AscendingOrder if self.sort_order == Qt.DescendingOrder 
                              else Qt.DescendingOrder)
        else:
            # New column, default to descending
            self.sort_column = logical_index
            self.sort_order = Qt.DescendingOrder
        
        # Update display
        self.update_processes(self.processes_data)
    
    def get_selected_pid(self):
        """Get PID of selected process"""
        selected = self.selectedItems()
        if selected:
            row = selected[0].row()
            pid_item = self.item(row, 0)
            if pid_item:
                return int(pid_item.text())
        return None
    
    def on_double_click(self):
        """Handle double-click to show process details"""
        pid = self.get_selected_pid()
        if pid:
            self.process_selected.emit(pid)
    
    def show_context_menu(self, position):
        """Show context menu for process actions"""
        pid = self.get_selected_pid()
        if not pid:
            return
        
        menu = QMenu()
        
        # Get process info
        proc_name = self.item(self.currentRow(), 1).text()
        
        details_action = menu.addAction("📋 View Details")
        menu.addSeparator()
        
        terminate_action = menu.addAction("🛑 Terminate (SIGTERM)")
        kill_action = menu.addAction("⚠️ Force Kill (SIGKILL)")
        menu.addSeparator()
        
        suspend_action = menu.addAction("⏸️ Suspend")
        resume_action = menu.addAction("▶️ Resume")
        menu.addSeparator()
        
        priority_action = menu.addAction("🎚️ Change Priority")
        
        action = menu.exec_(self.viewport().mapToGlobal(position))
        
        if action == details_action:
            self.process_selected.emit(pid)
        elif action == terminate_action:
            self.terminate_process(pid, proc_name, force=False)
        elif action == kill_action:
            self.terminate_process(pid, proc_name, force=True)
        elif action == suspend_action:
            self.suspend_process(pid, proc_name)
        elif action == resume_action:
            self.resume_process(pid, proc_name)
        elif action == priority_action:
            self.change_priority(pid, proc_name)
    
    def terminate_process(self, pid, name, force=False):
        """Terminate a process"""
        action = "force kill" if force else "terminate"
        reply = QMessageBox.question(
            self,
            "Confirm Action",
            f"Are you sure you want to {action} process '{name}' (PID: {pid})?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success, message = self.process_monitor.kill_process(pid, force)
            if success:
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.critical(self, "Error", message)
    
    def suspend_process(self, pid, name):
        """Suspend a process"""
        success, message = self.process_monitor.suspend_process(pid)
        if success:
            QMessageBox.information(self, "Success", message)
        else:
            QMessageBox.critical(self, "Error", message)
    
    def resume_process(self, pid, name):
        """Resume a process"""
        success, message = self.process_monitor.resume_process(pid)
        if success:
            QMessageBox.information(self, "Success", message)
        else:
            QMessageBox.critical(self, "Error", message)
    
    def change_priority(self, pid, name):
        """Change process priority"""
        nice_value, ok = QInputDialog.getInt(
            self,
            "Change Priority",
            f"Enter nice value for '{name}' (PID: {pid}):\n"
            "Range: -20 (highest priority) to 19 (lowest priority)",
            0, -20, 19, 1
        )
        
        if ok:
            success, message = self.process_monitor.change_priority(pid, nice_value)
            if success:
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.critical(self, "Error", message)
    
    def filter_processes(self, text):
        """Filter processes by search text"""
        if not text:
            self.setRowCount(len(self.processes_data))
            self.update_processes(self.processes_data)
            return
        
        text = text.lower()
        visible_row = 0
        
        for row in range(self.rowCount()):
            # Check if any column contains the search text
            show_row = False
            for col in range(self.columnCount()):
                item = self.item(row, col)
                if item and text in item.text().lower():
                    show_row = True
                    break
            
            self.setRowHidden(row, not show_row)
            if show_row:
                visible_row += 1
