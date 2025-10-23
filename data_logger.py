import sqlite3
import pandas as pd
import csv
from datetime import datetime
from typing import List, Dict
import config
import os

class DataLogger:
    def __init__(self):
        """Initialize the data logging system."""
        self.db_path = config.DATABASE_PATH
        self.csv_path = config.CSV_LOG_PATH
        self.init_database()
        self.init_csv()
        
    def init_database(self):
        """Initialize SQLite database with threat events table."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS threat_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                object_id TEXT,
                class TEXT,
                threat_level TEXT,
                confidence REAL,
                timestamp TEXT,
                bbox_x1 INTEGER,
                bbox_y1 INTEGER,
                bbox_x2 INTEGER,
                bbox_y2 INTEGER,
                center_x INTEGER,
                center_y INTEGER
            )
        ''')
        
        conn.commit()
        conn.close()
        
    def init_csv(self):
        """Initialize CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, 'w', newline='') as csvfile:
                fieldnames = ['object_id', 'class', 'threat_level', 'confidence', 
                             'timestamp', 'bbox_x1', 'bbox_y1', 'bbox_x2', 'bbox_y2',
                             'center_x', 'center_y']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
    
    def log_detections(self, detections: List[Dict], frame_timestamp: str = None):
        """
        Log detection events to both SQLite and CSV.
        
        Args:
            detections: List of detection dictionaries
            frame_timestamp: Optional timestamp, uses current time if None
        """
        if not detections:
            return
            
        if frame_timestamp is None:
            frame_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
        
        # Prepare data for logging
        log_entries = []
        for i, detection in enumerate(detections):
            object_id = f"obj_{frame_timestamp.replace(' ', '_').replace(':', '').replace('.', '')}_{i}"
            
            entry = {
                'object_id': object_id,
                'class': detection['class'],
                'threat_level': detection.get('threat_level', 'unknown'),
                'confidence': detection['confidence'],
                'timestamp': frame_timestamp,
                'bbox_x1': detection['bbox'][0],
                'bbox_y1': detection['bbox'][1],
                'bbox_x2': detection['bbox'][2],
                'bbox_y2': detection['bbox'][3],
                'center_x': detection['center'][0],
                'center_y': detection['center'][1]
            }
            log_entries.append(entry)
        
        # Log to SQLite
        self._log_to_sqlite(log_entries)
        
        # Log to CSV
        self._log_to_csv(log_entries)
    
    def _log_to_sqlite(self, entries: List[Dict]):
        """Log entries to SQLite database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for entry in entries:
            cursor.execute('''
                INSERT INTO threat_events 
                (object_id, class, threat_level, confidence, timestamp,
                 bbox_x1, bbox_y1, bbox_x2, bbox_y2, center_x, center_y)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                entry['object_id'], entry['class'], entry['threat_level'],
                entry['confidence'], entry['timestamp'],
                entry['bbox_x1'], entry['bbox_y1'], entry['bbox_x2'], entry['bbox_y2'],
                entry['center_x'], entry['center_y']
            ))
        
        conn.commit()
        conn.close()
    
    def _log_to_csv(self, entries: List[Dict]):
        """Log entries to CSV file."""
        with open(self.csv_path, 'a', newline='') as csvfile:
            fieldnames = ['object_id', 'class', 'threat_level', 'confidence', 
                         'timestamp', 'bbox_x1', 'bbox_y1', 'bbox_x2', 'bbox_y2',
                         'center_x', 'center_y']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            for entry in entries:
                writer.writerow(entry)
    
    def get_recent_events(self, limit: int = 100) -> pd.DataFrame:
        """Get recent threat events from database."""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT * FROM threat_events 
            ORDER BY timestamp DESC 
            LIMIT ?
        '''
        df = pd.read_sql_query(query, conn, params=(limit,))
        conn.close()
        return df
    
    def get_threat_statistics(self) -> Dict:
        """Get threat level statistics."""
        conn = sqlite3.connect(self.db_path)
        
        # Count by threat level
        threat_counts = pd.read_sql_query('''
            SELECT threat_level, COUNT(*) as count
            FROM threat_events
            GROUP BY threat_level
        ''', conn)
        
        # Count by class
        class_counts = pd.read_sql_query('''
            SELECT class, COUNT(*) as count
            FROM threat_events
            GROUP BY class
        ''', conn)
        
        conn.close()
        
        return {
            'threat_levels': threat_counts.to_dict('records'),
            'classes': class_counts.to_dict('records')
        }