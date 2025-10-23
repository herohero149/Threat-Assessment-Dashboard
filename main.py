#!/usr/bin/env python3
"""
Threat Assessment Dashboard - Main Application
AI-powered threat detection & classification system for aerial objects
"""

import cv2
import time
import threading
from datetime import datetime
import argparse
import sys
import os

from threat_detector import ThreatDetector
from data_logger import DataLogger
from dashboard import ThreatDashboard
from alert_system import AlertSystem
import config

class ThreatAssessmentSystem:
    def __init__(self, video_source=None):
        """Initialize the complete threat assessment system."""
        self.video_source = video_source or config.INPUT_VIDEO_PATH
        self.detector = ThreatDetector()
        self.logger = DataLogger()
        self.dashboard = ThreatDashboard()
        self.alert_system = AlertSystem()
        
        self.running = False
        self.last_log_time = time.time()
        
        print("🛡️  Threat Assessment Dashboard Initialized")
        print(f"📹 Video Source: {self.video_source}")
        print(f"🎯 Detection Model: {config.YOLO_MODEL_PATH}")
        print(f"⚠️  Alert Threshold: {config.ALERT_THRESHOLD} threats")
        print(f"📊 Log Interval: {config.LOG_INTERVAL} seconds")
        print("-" * 60)
    
    def process_video(self, show_video=True, save_output=True):
        """
        Process video for threat detection and assessment.
        
        Args:
            show_video: Whether to display video in real-time
            save_output: Whether to save annotated video output
        """
        # Initialize video capture
        if self.video_source.isdigit():
            cap = cv2.VideoCapture(int(self.video_source))
        else:
            cap = cv2.VideoCapture(self.video_source)
            
        if not cap.isOpened():
            print(f"❌ Error: Could not open video source: {self.video_source}")
            return
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"📺 Video Properties: {width}x{height} @ {fps}fps")
        
        # Initialize video writer if saving output
        out = None
        if save_output:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(config.OUTPUT_VIDEO_PATH, fourcc, fps, (width, height))
            print(f"💾 Saving output to: {config.OUTPUT_VIDEO_PATH}")
        
        self.running = True
        frame_count = 0
        
        try:
            while self.running and cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    print("📹 End of video or failed to read frame")
                    break
                
                frame_count += 1
                current_time = time.time()
                
                # Detect objects in frame
                detections = self.detector.detect_objects(frame)
                
                # Classify threat levels
                for detection in detections:
                    detection['threat_level'] = self.detector.classify_threat_level(detection)
                
                # Check for alerts
                alert_info = self.alert_system.check_threats(detections)
                
                # Log detections every LOG_INTERVAL seconds
                if current_time - self.last_log_time >= config.LOG_INTERVAL:
                    if detections:
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
                        self.logger.log_detections(detections, timestamp)
                        print(f"📝 Logged {len(detections)} detections at {timestamp}")
                    self.last_log_time = current_time
                
                # Annotate frame
                annotated_frame = self.detector.annotate_frame(frame, detections)
                
                # Add system info overlay
                self.add_system_overlay(annotated_frame, detections, alert_info, frame_count)
                
                # Save frame to output video
                if out is not None:
                    out.write(annotated_frame)
                
                # Display frame
                if show_video:
                    cv2.imshow('Threat Assessment Dashboard', annotated_frame)
                    
                    # Handle key presses
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q'):
                        print("🛑 User requested quit")
                        break
                    elif key == ord('s'):
                        # Save current dashboard
                        self.dashboard.save_dashboard(f'dashboard_{frame_count}.png')
                    elif key == ord('c'):
                        # Clear active alerts
                        self.alert_system.clear_active_alerts()
                
                # Small delay to prevent overwhelming the system
                time.sleep(0.01)
                
        except KeyboardInterrupt:
            print("\n🛑 Interrupted by user")
        finally:
            self.cleanup(cap, out)
    
    def add_system_overlay(self, frame, detections, alert_info, frame_count):
        """Add system information overlay to frame."""
        overlay_y = 30
        
        # System status
        status_text = f"Frame: {frame_count} | Detections: {len(detections)}"
        cv2.putText(frame, status_text, (10, overlay_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        overlay_y += 30
        
        # Threat summary
        if detections:
            threat_counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
            missile_count = 0
            for det in detections:
                level = det.get('threat_level', 'unknown')
                if level in threat_counts:
                    threat_counts[level] += 1
                if det.get('class') == 'missile':
                    missile_count += 1
            
            threat_text = f"Threats - Critical: {threat_counts['critical']} | High: {threat_counts['high']} | Medium: {threat_counts['medium']} | Low: {threat_counts['low']}"
            cv2.putText(frame, threat_text, (10, overlay_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            overlay_y += 25
            
            # Special missile indicator
            if missile_count > 0:
                missile_text = f"🚀 MISSILES DETECTED: {missile_count}"
                cv2.putText(frame, missile_text, (10, overlay_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                overlay_y += 30
        
        # Alert status
        if alert_info['triggered']:
            alert_color = (0, 0, 255) if alert_info['level'] == 'critical' else (0, 165, 255)
            cv2.putText(frame, f"ALERT: {alert_info['message']}", (10, overlay_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, alert_color, 2)
        
        # Instructions
        instructions = "Press 'q' to quit, 's' to save dashboard, 'c' to clear alerts"
        cv2.putText(frame, instructions, (10, frame.shape[0] - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    
    def run_dashboard_thread(self):
        """Run dashboard in separate thread."""
        def update_dashboard():
            while self.running:
                try:
                    self.dashboard.update_dashboard()
                    time.sleep(2)  # Update every 2 seconds
                except Exception as e:
                    print(f"Dashboard update error: {e}")
                    time.sleep(5)
        
        dashboard_thread = threading.Thread(target=update_dashboard, daemon=True)
        dashboard_thread.start()
        return dashboard_thread
    
    def cleanup(self, cap, out):
        """Clean up resources."""
        self.running = False
        
        if cap:
            cap.release()
        if out:
            out.release()
        cv2.destroyAllWindows()
        
        print("\n📊 Final Statistics:")
        alert_summary = self.alert_system.get_alert_summary()
        print(f"Total Alerts: {alert_summary['total_alerts']}")
        print(f"Critical: {alert_summary['critical_alerts']}, Warning: {alert_summary['warning_alerts']}")
        
        # Save final dashboard
        self.dashboard.save_dashboard('final_dashboard.png')
        print("💾 Final dashboard saved as 'final_dashboard.png'")
        print("🏁 Threat Assessment System shutdown complete")

def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(description='Threat Assessment Dashboard')
    parser.add_argument('--video', '-v', type=str, 
                       help='Video file path or camera index (default: config.INPUT_VIDEO_PATH)')
    parser.add_argument('--no-display', action='store_true',
                       help='Run without video display (headless mode)')
    parser.add_argument('--no-save', action='store_true',
                       help='Do not save output video')
    parser.add_argument('--dashboard-only', action='store_true',
                       help='Show dashboard only (no video processing)')
    
    args = parser.parse_args()
    
    # Initialize system
    video_source = args.video if args.video else config.INPUT_VIDEO_PATH
    system = ThreatAssessmentSystem(video_source)
    
    try:
        if args.dashboard_only:
            # Show dashboard only
            print("📊 Starting dashboard-only mode...")
            system.dashboard.show_dashboard()
            input("Press Enter to exit...")
        else:
            # Start dashboard thread
            dashboard_thread = system.run_dashboard_thread()
            
            # Process video
            system.process_video(
                show_video=not args.no_display,
                save_output=not args.no_save
            )
            
    except Exception as e:
        print(f"❌ System error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())