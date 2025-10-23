# Demo Configuration for Threat Assessment Dashboard

# Object Detection Settings
YOLO_MODEL_PATH = "yolov8n.pt"
CONFIDENCE_THRESHOLD = 0.3  # Lower threshold for demo
IOU_THRESHOLD = 0.45

# Threat Classification Settings
THREAT_CLASSES = {
    'airplane': 'high',
    'helicopter': 'high', 
    'drone': 'medium',
    'bird': 'low',
    'person': 'medium'
}

DEFAULT_THREAT_LEVEL = 'medium'

# Alert System Settings
ALERT_THRESHOLD = 2  # Lower threshold for demo
LOG_INTERVAL = 3  # More frequent logging for demo

# Database Settings
DATABASE_PATH = "demo_threat_logs.db"
CSV_LOG_PATH = "demo_threat_events.csv"

# Video Settings
INPUT_VIDEO_PATH = "demo_input.mp4"
OUTPUT_VIDEO_PATH = "demo_annotated_output.mp4"
DISPLAY_REALTIME = True

# Dashboard Settings
DASHBOARD_UPDATE_INTERVAL = 1000
HEATMAP_GRID_SIZE = 20
