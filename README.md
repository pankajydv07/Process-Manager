# Process Manager - CPU/I/O-Bound Classification

A comprehensive Process Manager application built with Python that monitors and manages system processes with intelligent CPU-bound/I/O-bound classification.

![Process Manager](screenshot.png)

## Features

### 🔍 Process Monitoring
- **Real-time process information** including PID, name, user, status, priority, and more
- **Resource utilization tracking**: CPU usage, memory usage, I/O statistics
- **Process relationships**: View parent-child process hierarchies
- **Auto-refresh** with configurable intervals (1-10 seconds)

### 🏷️ Smart Classification
- **CPU-Bound Detection**: Processes with high CPU usage and low I/O activity
- **I/O-Bound Detection**: Processes with high I/O activity and low CPU usage
- **Mixed Classification**: Processes with moderate CPU and I/O usage
- **Idle Detection**: Processes with minimal resource usage
- **Color-coded visualization**: Red (CPU-Bound), Blue (I/O-Bound), Green (Mixed), Gray (Idle)
- **Historical tracking**: 60-second sliding window for accurate classification

### 🎛️ Process Management
- **Terminate Process** (SIGTERM) - Graceful shutdown
- **Force Kill** (SIGKILL) - Immediate termination
- **Suspend Process** (SIGSTOP) - Pause execution
- **Resume Process** (SIGCONT) - Continue execution
- **Change Priority** (renice) - Adjust process priority (-20 to 19)

### 📊 System Overview Dashboard
- **CPU Usage**: Total and per-core utilization
- **Memory Usage**: RAM and swap with visual progress bars
- **Disk I/O**: Read/write throughput and operation counts
- **Network I/O**: Bytes sent and received
- **System Information**: Uptime, process count, load average

### 📈 Detailed Process View
- **Comprehensive Information**: Executable path, working directory, command line
- **Historical Graphs**: Real-time CPU and memory usage charts
- **I/O Statistics**: Detailed read/write metrics with graphs
- **Open Files**: List of files opened by the process
- **Network Connections**: Active TCP/UDP connections
- **Child Processes**: View child process PIDs

### 💾 Export & Analysis
- **Export to CSV**: Spreadsheet-compatible format
- **Export to JSON**: Structured data format
- **Searchable & Filterable**: Quick process lookup
- **Sortable Columns**: Click headers to sort by any metric

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Step 1: Clone or Download
```bash
cd d:\VScode\OSProject
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install psutil PyQt5 matplotlib pandas pyqtgraph
```

### Step 3: Run the Application
```bash
python main.py
```

## Usage

### Basic Operations

1. **View Processes**: The main table displays all running processes with their classifications
2. **Search**: Use the search box to filter processes by name, PID, or user
3. **Sort**: Click column headers to sort by different metrics
4. **Filter by Classification**: Use the dropdown to show only specific process types
5. **Refresh Interval**: Adjust auto-refresh frequency (1s, 2s, 5s, 10s)

### Process Management

**Right-click** on any process to access management options:
- View Details
- Terminate (SIGTERM)
- Force Kill (SIGKILL)
- Suspend
- Resume
- Change Priority

**Double-click** any process to view detailed information with historical graphs.

### Understanding Classifications

#### 🔴 CPU-Bound
Processes that spend most of their time executing CPU instructions:
- **Characteristics**: High CPU usage (>70%), low I/O activity
- **Examples**: Video encoding, mathematical computations, compression
- **Color**: Red background

#### 🔵 I/O-Bound
Processes that spend most of their time waiting for I/O operations:
- **Characteristics**: High I/O throughput (>5 MB/s), low CPU usage (<30%)
- **Examples**: Database servers, file copying, backup tools
- **Color**: Blue/Cyan background

#### 🟢 Mixed
Processes with moderate CPU and I/O activity:
- **Characteristics**: Balanced resource usage
- **Examples**: Web browsers, IDEs, general applications
- **Color**: Green background

#### ⚪ Idle
Processes with minimal activity:
- **Characteristics**: Low CPU (<5%) and low I/O (<0.1 MB/s)
- **Examples**: Background services, sleeping processes
- **Color**: Gray background

### Export Data

1. Click the **Export** button or use File → Export menu
2. Choose format (CSV or JSON)
3. Select save location
4. Data includes all visible processes with current metrics

## Architecture

```
process_manager/
├── main.py                 # Application entry point
├── gui/
│   ├── main_window.py      # Main application window
│   ├── process_table.py    # Process list table widget
│   ├── detail_window.py    # Process detail dialog
│   └── system_overview.py  # System statistics dashboard
├── core/
│   ├── process_monitor.py  # Process data collection
│   ├── classifier.py       # CPU/IO-bound classification
│   └── system_stats.py     # System-wide statistics
├── utils/
│   ├── config.py           # Configuration management
│   └── export.py           # Data export functionality
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Classification Algorithm

The classification system uses a **60-second sliding window** to analyze process behavior:

```python
def classify_process(cpu_percent, io_throughput):
    """
    Classify based on resource usage patterns
    
    CPU-Bound: CPU > 70% AND I/O < 1 MB/s
    I/O-Bound: CPU < 30% AND I/O > 5 MB/s
    Mixed: Moderate CPU (>10%) OR I/O (>0.5 MB/s)
    Idle: CPU < 5% AND I/O < 0.1 MB/s
    """
```

### Why Sliding Window?
- **Accurate Classification**: Avoids misclassification from temporary spikes
- **Historical Context**: Considers process behavior over time
- **Adaptive**: Automatically adjusts as process behavior changes

## Configuration

Settings are stored in `~/.process_manager/config.json`:

```json
{
    "refresh_interval": 2,
    "theme": "light",
    "visible_columns": [...],
    "cpu_bound_threshold": 70,
    "io_bound_threshold": 50,
    "classification_window": 60
}
```

## Platform Compatibility

### ✅ Windows
- Full support for all features
- Requires Administrator privileges for some operations (kill, priority change)

### ✅ Linux
- Full support for all features
- Requires root/sudo for some operations
- Additional file descriptor and I/O statistics

### ✅ macOS
- Full support for all features
- Some operations may require elevated privileges

## Requirements

- **psutil** (>=5.9.0): Cross-platform library for process and system monitoring
- **PyQt5** (>=5.15.0): GUI framework
- **matplotlib** (>=3.5.0): Graph plotting
- **pandas** (>=1.3.0): Data manipulation and export
- **pyqtgraph** (>=0.12.0): Real-time plotting

## Performance

- **Low Overhead**: Minimal impact on system resources
- **Efficient Updates**: Incremental data collection
- **Lazy Loading**: Process details loaded on-demand
- **Thread-safe**: Non-blocking UI updates

## Troubleshooting

### Permission Errors
**Problem**: "Access denied" when managing processes  
**Solution**: Run with elevated privileges (Administrator/sudo)

### Missing I/O Statistics
**Problem**: I/O columns show zeros or "N/A"  
**Solution**: 
- Windows: Requires Administrator privileges
- Linux: Enable process accounting or run as root

### High CPU Usage
**Problem**: Application uses too much CPU  
**Solution**: Increase refresh interval to 5s or 10s

### Process Not Found
**Problem**: "Process does not exist" error  
**Solution**: Process terminated between refresh cycles (normal behavior)

## Advanced Features

### Command-line Arguments
```bash
# Show specific process
python main.py --pid 1234

# Set refresh interval
python main.py --interval 5

# Enable verbose logging
python main.py --verbose
```

### Keyboard Shortcuts
- **Ctrl+R**: Refresh immediately
- **Ctrl+F**: Focus search box
- **Ctrl+E**: Export data
- **F5**: Refresh
- **Delete**: Terminate selected process

## Development

### Running Tests
```bash
python -m pytest tests/
```

### Code Structure
- **Separation of Concerns**: GUI, core logic, and utilities are separated
- **Modular Design**: Easy to extend with new features
- **Type Hints**: Improved code readability and IDE support

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open-source and available under the MIT License.

## Known Limitations

1. **I/O Wait Time**: Direct I/O wait percentage is not available on all platforms
2. **Network Per-Process**: Network usage is system-wide, not per-process (without root)
3. **Windows Limitations**: Some Unix-specific features (file descriptors) not available
4. **Elevated Privileges**: Many management features require admin/root access

## Future Enhancements

- [ ] Dark mode theme
- [ ] Alerts and notifications
- [ ] Process filtering by custom rules
- [ ] Historical data persistence
- [ ] Remote process monitoring
- [ ] Plugin system for custom analyzers
- [ ] Command-line interface (CLI) mode

## Support

For issues, questions, or feature requests, please create an issue on the project repository.

## Acknowledgments

- **psutil**: Giampaolo Rodola and contributors
- **PyQt5**: Riverbank Computing
- **matplotlib**: matplotlib development team
- **pandas**: pandas development team

---

**Version**: 1.0  
**Author**: Process Manager Development Team  
**Last Updated**: November 2025
