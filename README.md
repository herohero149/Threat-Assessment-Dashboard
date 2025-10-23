# Threat Assessment Dashboard

AI-powered threat detection & classification system for aerial objects (drones, planes, unknown objects). This system provides real-time threat assessment with comprehensive logging and visualization capabilities.

## Features

🎯 **Object Detection**: YOLOv8-powered detection of aerial objects in video streams
🚨 **Threat Classification**: Intelligent threat level assessment (High/Medium/Low)
📊 **Real-time Dashboard**: Live threat visualization with heatmaps and statistics
📝 **Comprehensive Logging**: Events logged every 5 seconds to CSV and SQLite
🎬 **Annotated Video Output**: Bounding boxes with threat level indicators
⚠️ **Alert System**: Configurable alerts when threat thresholds are exceeded

## Installation

1. **Clone or download the project files**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Prepare your video file**:
   - Place your video file in the project directory
   - Update `INPUT_VIDEO_PATH` in `config.py` or use command line arguments

## Usage

### Basic Usage
```bash
python main.py
```

### Command Line Options
```bash
# Use specific video file
python main.py --video path/to/your/video.mp4

# Use webcam (camera index 0)
python main.py --video 0

# Run without video display (headless)
python main.py --no-display

# Don't save output video
python main.py --no-save

# Show dashboard only (no video processing)
python main.py --dashboard-only
```

### Interactive Controls
- **'q'**: Quit the application
- **'s'**: Save current dashboard as image
- **'c'**: Clear active alerts

## Configuration

Edit `config.py` to customize system behavior:

```python
# Detection settings
CONFIDENCE_THRESHOLD = 0.5  # Detection confidence threshold
ALERT_THRESHOLD = 3         # Alert when this many threats detected

# Threat classification
THREAT_CLASSES = {
    'airplane': 'high',
    'helicopter': 'high', 
    'drone': 'medium',
    'bird': 'low',
    'person': 'medium'
}

# Logging
LOG_INTERVAL = 5  # Log events every 5 seconds
```

## Output Files

The system generates several output files:

- **`annotated_output.mp4`**: Video with threat detection annotations
- **`threat_events.csv`**: CSV log of all detected threats
- **`threat_logs.db`**: SQLite database with detailed event data
- **`threat_dashboard.png`**: Dashboard screenshots
- **`final_dashboard.png`**: Final system statistics

## System Architecture

### Core Components

1. **ThreatDetector** (`threat_detector.py`)
   - YOLOv8-based object detection
   - Threat level classification
   - Frame annotation

2. **DataLogger** (`data_logger.py`)
   - SQLite and CSV logging
   - Event data management
   - Statistics generation

3. **ThreatDashboard** (`dashboard.py`)
   - Real-time visualization
   - Threat heatmaps
   - Statistical charts

4. **AlertSystem** (`alert_system.py`)
   - Configurable threat alerts
   - Alert history tracking
   - Console notifications

### Data Flow

```
Video Input → Object Detection → Threat Classification → Logging & Alerts → Dashboard Visualization
```

## Threat Classification Logic

The system classifies threats based on:

1. **Object Class**: Predefined threat levels for different object types
2. **Detection Confidence**: High confidence can escalate threat levels
3. **Configurable Rules**: Easily customizable in `config.py`

### Default Threat Levels
- **High**: Airplanes, helicopters
- **Medium**: Drones, persons, unknown objects
- **Low**: Birds

## Dashboard Components

1. **Threat Level Distribution**: Pie chart of threat levels
2. **Object Class Distribution**: Bar chart of detected object types
3. **Threat Location Heatmap**: Spatial distribution of threats
4. **Detection Timeline**: Time-series of threat detections

## Alert System

Alerts are triggered when:
- Any high-threat object is detected
- Medium-threat objects exceed the configured threshold
- Combined high/medium threats exceed threshold

Alert levels:
- **🚨 CRITICAL**: High-threat objects detected
- **⚠️ WARNING**: Threshold exceeded
- **ℹ️ INFO**: General notifications

## Database Schema

### SQLite Table: `threat_events`
```sql
CREATE TABLE threat_events (
    id INTEGER PRIMARY KEY,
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
);
```

## Performance Considerations

- **GPU Acceleration**: Automatically uses CUDA if available
- **Frame Processing**: Optimized for real-time performance
- **Memory Management**: Efficient handling of video streams
- **Logging Intervals**: Configurable to balance detail vs. performance

## Troubleshooting

### Common Issues

1. **Video file not found**
   - Check file path in `config.py`
   - Use absolute paths if needed

2. **YOLO model download**
   - First run will download YOLOv8 model automatically
   - Ensure internet connection for initial setup

3. **Performance issues**
   - Reduce video resolution
   - Increase `LOG_INTERVAL`
   - Lower `CONFIDENCE_THRESHOLD`

4. **Display issues**
   - Use `--no-display` for headless operation
   - Check OpenCV installation

## Dependencies

- **opencv-python**: Video processing and display
- **ultralytics**: YOLOv8 object detection
- **torch**: Deep learning framework
- **pandas**: Data manipulation
- **matplotlib/seaborn**: Visualization
- **numpy**: Numerical operations

## License

This project is designed for educational and demonstration purposes. Ensure compliance with local regulations when using for actual security applications.

## Future Enhancements

- Multi-camera support
- Advanced threat scoring algorithms
- Integration with external alert systems
- Web-based dashboard interface
- Historical trend analysis
- Custom model training capabilities