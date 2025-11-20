"""
Configuration management for the Process Manager
"""
import json
import os
from pathlib import Path


class Config:
    """Configuration manager"""
    
    DEFAULT_CONFIG = {
        'refresh_interval': 2,  # seconds
        'theme': 'light',  # light or dark
        'visible_columns': [
            'PID', 'Name', 'User', 'CPU %', 'Memory %', 
            'Status', 'Classification', 'I/O Read', 'I/O Write'
        ],
        'cpu_bound_threshold': 70,
        'io_bound_threshold': 50,
        'classification_window': 60,  # seconds
        'alerts_enabled': True,
        'high_cpu_alert': 90,
        'high_memory_alert': 90
    }
    
    def __init__(self):
        self.config_dir = Path.home() / '.process_manager'
        self.config_file = self.config_dir / 'config.json'
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from file or create default"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    # Merge with defaults to handle new keys
                    config = self.DEFAULT_CONFIG.copy()
                    config.update(loaded)
                    return config
            except Exception as e:
                print(f"Error loading config: {e}")
                return self.DEFAULT_CONFIG.copy()
        return self.DEFAULT_CONFIG.copy()
    
    def save_config(self):
        """Save current configuration to file"""
        try:
            self.config_dir.mkdir(exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key, default=None):
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """Set configuration value"""
        self.config[key] = value
        self.save_config()
