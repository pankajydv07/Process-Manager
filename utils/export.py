"""
Export functionality for process data
"""
import csv
import json
from datetime import datetime


class DataExporter:
    """Export process data to various formats"""
    
    @staticmethod
    def export_to_csv(data, filename):
        """Export process data to CSV file"""
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                if not data:
                    return False
                
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
            return True
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    @staticmethod
    def export_to_json(data, filename):
        """Export process data to JSON file"""
        try:
            export_data = {
                'timestamp': datetime.now().isoformat(),
                'processes': data
            }
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=4)
            return True
        except Exception as e:
            print(f"Error exporting to JSON: {e}")
            return False
