# Configuration settings for Threat Assessment Dashboard

# Object Detection Settings
YOLO_MODEL_PATH = "yolov8n.pt"  # Will download automatically if not present
CONFIDENCE_THRESHOLD = 0.5
IOU_THRESHOLD = 0.45

# Threat Classification Settings
THREAT_CLASSES = {
    'airplane': 'high',
    'helicopter': 'high', 
    'drone': 'medium',
    'missile': 'critical',  # New missile class
    'bird': 'low',
    'person': 'medium'
}

# Default threat level for unknown objects
DEFAULT_THREAT_LEVEL = 'medium'

# Missile Detection Settings
MISSILE_DETECTION_ENABLED = True
MISSILE_ASPECT_RATIO_MIN = 3.0  # Length/width ratio for missile shape
MISSILE_ASPECT_RATIO_MAX = 15.0
MISSILE_MIN_SPEED = 50  # Minimum speed threshold (pixels per frame)
MISSILE_SIZE_THRESHOLD = (10, 200)  # Min and max size for missiles

# Alert System Settings
ALERT_THRESHOLD = 3  # Alert if more than 3 high/medium threats detected
LOG_INTERVAL = 5  # Log events every 5 seconds

# Database Settings
DATABASE_PATH = "threat_logs.db"
CSV_LOG_PATH = "threat_events.csv"

# Video Settings
INPUT_VIDEO_PATH = "input_video.mp4"  # Change to your video file
OUTPUT_VIDEO_PATH = "annotated_output.mp4"
DISPLAY_REALTIME = True

# Dashboard Settings
DASHBOARD_UPDATE_INTERVAL = 1000  # milliseconds
HEATMAP_GRID_SIZE = 20