#!/usr/bin/env python3
"""
Demo Setup Script for Threat Assessment Dashboard
Creates sample data and demonstrates system capabilities
"""

import cv2
import numpy as np
import os
from datetime import datetime, timedelta
import random

def create_demo_video(filename="demo_video.mp4", duration=30, fps=30):
    """
    Create a demo video with simulated aerial objects for testing.
    
    Args:
        filename: Output video filename
        duration: Video duration in seconds
        fps: Frames per second
    """
    width, height = 1280, 720
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(filename, fourcc, fps, (width, height))
    
    total_frames = duration * fps
    
    # Define moving objects (simulated aircraft/drones)
    objects = [
        {'type': 'airplane', 'start_pos': (100, 200), 'velocity': (3, 1), 'size': (80, 30), 'color': (255, 255, 255)},
        {'type': 'drone', 'start_pos': (800, 400), 'velocity': (-2, -1), 'size': (40, 40), 'color': (0, 255, 255)},
        {'type': 'helicopter', 'start_pos': (600, 150), 'velocity': (1, 2), 'size': (60, 45), 'color': (255, 0, 255)},
        {'type': 'bird', 'start_pos': (300, 500), 'velocity': (4, -2), 'size': (20, 15), 'color': (0, 255, 0)},
    ]
    
    print(f"🎬 Creating demo video: {filename}")
    print(f"📏 Resolution: {width}x{height}")
    print(f"⏱️  Duration: {duration}s @ {fps}fps")
    print(f"🎯 Objects: {len(objects)} simulated aerial objects")
    
    for frame_num in range(total_frames):
        # Create sky background
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Add gradient sky effect
        for y in range(height):
            intensity = int(50 + (y / height) * 100)
            frame[y, :] = [intensity, intensity, min(255, intensity + 50)]
        
        # Add some clouds
        if frame_num % 60 == 0:  # Every 2 seconds
            cloud_x = random.randint(0, width - 200)
            cloud_y = random.randint(0, height // 3)
            cv2.ellipse(frame, (cloud_x, cloud_y), (100, 40), 0, 0, 360, (200, 200, 200), -1)
        
        # Draw and move objects
        for obj in objects:
            # Calculate current position
            current_x = obj['start_pos'][0] + obj['velocity'][0] * frame_num
            current_y = obj['start_pos'][1] + obj['velocity'][1] * frame_num
            
            # Wrap around screen edges
            current_x = current_x % width
            current_y = current_y % height
            
            # Draw object (simplified representation)
            obj_w, obj_h = obj['size']
            color = obj['color']
            
            if obj['type'] == 'airplane':
                # Draw airplane shape
                pts = np.array([
                    [current_x - obj_w//2, current_y],
                    [current_x + obj_w//2, current_y],
                    [current_x + obj_w//4, current_y - obj_h//2],
                    [current_x - obj_w//4, current_y - obj_h//2]
                ], np.int32)
                cv2.fillPoly(frame, [pts], color)
                
            elif obj['type'] == 'drone':
                # Draw drone (square with rotors)
                cv2.rectangle(frame, 
                            (int(current_x - obj_w//2), int(current_y - obj_h//2)),
                            (int(current_x + obj_w//2), int(current_y + obj_h//2)),
                            color, -1)
                # Add rotors
                cv2.circle(frame, (int(current_x - obj_w//3), int(current_y - obj_h//3)), 8, color, 2)
                cv2.circle(frame, (int(current_x + obj_w//3), int(current_y - obj_h//3)), 8, color, 2)
                cv2.circle(frame, (int(current_x - obj_w//3), int(current_y + obj_h//3)), 8, color, 2)
                cv2.circle(frame, (int(current_x + obj_w//3), int(current_y + obj_h//3)), 8, color, 2)
                
            elif obj['type'] == 'helicopter':
                # Draw helicopter body
                cv2.ellipse(frame, (int(current_x), int(current_y)), (obj_w//2, obj_h//2), 0, 0, 360, color, -1)
                # Add rotor
                cv2.line(frame, (int(current_x - obj_w//2), int(current_y - obj_h)), 
                        (int(current_x + obj_w//2), int(current_y - obj_h)), color, 3)
                
            else:  # bird
                # Draw bird shape
                cv2.ellipse(frame, (int(current_x), int(current_y)), (obj_w//2, obj_h//2), 0, 0, 360, color, -1)
        
        # Add frame number and timestamp
        timestamp = datetime.now() + timedelta(seconds=frame_num/fps)
        cv2.putText(frame, f"Frame: {frame_num}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, timestamp.strftime("%Y-%m-%d %H:%M:%S"), (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        out.write(frame)
        
        # Progress indicator
        if frame_num % (fps * 5) == 0:  # Every 5 seconds
            progress = (frame_num / total_frames) * 100
            print(f"📹 Progress: {progress:.1f}%")
    
    out.release()
    print(f"✅ Demo video created: {filename}")
    return filename

def setup_demo_environment():
    """Set up the demo environment with sample configuration."""
    
    print("🚀 Setting up Threat Assessment Dashboard Demo")
    print("=" * 50)
    
    # Create demo video
    demo_video = create_demo_video("demo_input.mp4", duration=60, fps=30)
    
    # Update config for demo
    demo_config = f'''# Demo Configuration for Threat Assessment Dashboard

# Object Detection Settings
YOLO_MODEL_PATH = "yolov8n.pt"
CONFIDENCE_THRESHOLD = 0.3  # Lower threshold for demo
IOU_THRESHOLD = 0.45

# Threat Classification Settings
THREAT_CLASSES = {{
    'airplane': 'high',
    'helicopter': 'high', 
    'drone': 'medium',
    'bird': 'low',
    'person': 'medium'
}}

DEFAULT_THREAT_LEVEL = 'medium'

# Alert System Settings
ALERT_THRESHOLD = 2  # Lower threshold for demo
LOG_INTERVAL = 3  # More frequent logging for demo

# Database Settings
DATABASE_PATH = "demo_threat_logs.db"
CSV_LOG_PATH = "demo_threat_events.csv"

# Video Settings
INPUT_VIDEO_PATH = "{demo_video}"
OUTPUT_VIDEO_PATH = "demo_annotated_output.mp4"
DISPLAY_REALTIME = True

# Dashboard Settings
DASHBOARD_UPDATE_INTERVAL = 1000
HEATMAP_GRID_SIZE = 20
'''
    
    with open('demo_config.py', 'w', encoding='utf-8') as f:
        f.write(demo_config)
    
    # Create demo run script
    demo_script = '''#!/usr/bin/env python3
"""
Demo Runner for Threat Assessment Dashboard
"""

import sys
import os

# Use demo configuration
sys.path.insert(0, '.')
import demo_config as config
sys.modules['config'] = config

from main import main

if __name__ == "__main__":
    print("Starting Threat Assessment Dashboard Demo")
    print("Using demo video with simulated aerial objects")
    print("Demo uses lower thresholds for more activity")
    print("-" * 60)
    main()
'''
    
    with open('run_demo.py', 'w', encoding='utf-8') as f:
        f.write(demo_script)
    
    # Make demo script executable
    os.chmod('run_demo.py', 0o755)
    
    print("\nDemo environment setup complete!")
    print("\nDemo Files Created:")
    print(f"   {demo_video} - Demo video with simulated objects")
    print("   demo_config.py - Demo configuration")
    print("   run_demo.py - Demo runner script")
    
    print("\nTo run the demo:")
    print("   python run_demo.py")
    
    print("\nDemo Features:")
    print("   - Simulated airplane, drone, helicopter, and bird objects")
    print("   - Lower detection thresholds for more activity")
    print("   - Frequent logging (every 3 seconds)")
    print("   - Alert threshold set to 2 for demonstration")
    
    return demo_video

if __name__ == "__main__":
    setup_demo_environment()