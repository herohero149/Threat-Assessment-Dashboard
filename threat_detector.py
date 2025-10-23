import cv2
import numpy as np
from ultralytics import YOLO
import torch
from typing import List, Tuple, Dict
import config

class ThreatDetector:
    def __init__(self):
        """Initialize the threat detection system."""
        self.model = YOLO(config.YOLO_MODEL_PATH)
        self.threat_classes = config.THREAT_CLASSES
        self.confidence_threshold = config.CONFIDENCE_THRESHOLD
        self.previous_detections = []  # For tracking movement
        self.frame_count = 0
        
    def detect_objects(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect objects in a frame using YOLOv8 and enhanced missile detection.
        
        Args:
            frame: Input video frame
            
        Returns:
            List of detected objects with bounding boxes and metadata
        """
        self.frame_count += 1
        results = self.model(frame, conf=self.confidence_threshold, iou=config.IOU_THRESHOLD)
        detections = []
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for i, box in enumerate(boxes):
                    # Extract bounding box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = box.conf[0].cpu().numpy()
                    class_id = int(box.cls[0].cpu().numpy())
                    class_name = self.model.names[class_id]
                    
                    detection = {
                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                        'confidence': float(confidence),
                        'class': class_name,
                        'class_id': class_id,
                        'center': [int((x1 + x2) / 2), int((y1 + y2) / 2)],
                        'width': int(x2 - x1),
                        'height': int(y2 - y1),
                        'frame_id': self.frame_count
                    }
                    
                    # Enhanced missile detection for airplane-classified objects
                    if config.MISSILE_DETECTION_ENABLED and class_name == 'airplane':
                        detection = self.analyze_for_missile(detection)
                    
                    detections.append(detection)
        
        # Update tracking history
        self.previous_detections = detections.copy()
        return detections
    
    def classify_threat_level(self, detection: Dict) -> str:
        """
        Classify threat level based on object class and confidence.
        
        Args:
            detection: Detection dictionary with class and confidence
            
        Returns:
            Threat level: 'critical', 'high', 'medium', or 'low'
        """
        class_name = detection['class'].lower()
        confidence = detection['confidence']
        
        # Get base threat level from class
        base_threat = self.threat_classes.get(class_name, config.DEFAULT_THREAT_LEVEL)
        
        # Missiles are always critical threat
        if class_name == 'missile':
            return 'critical'
        
        # Adjust threat level based on confidence
        if confidence > 0.8:
            if base_threat == 'low':
                return 'medium'
            elif base_threat == 'medium':
                return 'high'
            elif base_threat == 'high':
                return 'critical'
        elif confidence < 0.6:
            if base_threat == 'critical':
                return 'high'
            elif base_threat == 'high':
                return 'medium'
            elif base_threat == 'medium':
                return 'low'
                
        return base_threat
    
    def analyze_for_missile(self, detection: Dict) -> Dict:
        """
        Analyze if an airplane detection is actually a missile based on shape and movement.
        
        Args:
            detection: Detection dictionary
            
        Returns:
            Updated detection with potential missile classification
        """
        width = detection['width']
        height = detection['height']
        
        # Calculate aspect ratio (length/width)
        if width > height:
            aspect_ratio = width / height
        else:
            aspect_ratio = height / width
        
        # Size analysis
        object_size = max(width, height)
        is_small_fast_object = (config.MISSILE_SIZE_THRESHOLD[0] <= object_size <= config.MISSILE_SIZE_THRESHOLD[1])
        
        # Shape analysis - missiles are typically very elongated
        is_missile_shape = (config.MISSILE_ASPECT_RATIO_MIN <= aspect_ratio <= config.MISSILE_ASPECT_RATIO_MAX)
        
        # Movement analysis (if we have previous frame data)
        is_high_speed = False
        if len(self.previous_detections) > 0:
            # Find closest previous detection for speed calculation
            min_distance = float('inf')
            closest_prev = None
            
            for prev_det in self.previous_detections:
                if prev_det['class'] == 'airplane':  # Only compare with airplane detections
                    distance = np.sqrt((detection['center'][0] - prev_det['center'][0])**2 + 
                                     (detection['center'][1] - prev_det['center'][1])**2)
                    if distance < min_distance:
                        min_distance = distance
                        closest_prev = prev_det
            
            # Calculate speed (pixels per frame)
            if closest_prev and min_distance < 200:  # Reasonable tracking distance
                speed = min_distance
                is_high_speed = speed > config.MISSILE_MIN_SPEED
        
        # Missile classification logic
        missile_indicators = 0
        if is_missile_shape:
            missile_indicators += 2  # Shape is most important
        if is_small_fast_object:
            missile_indicators += 1
        if is_high_speed:
            missile_indicators += 2
        
        # If we have strong missile indicators, reclassify
        if missile_indicators >= 2:
            detection['class'] = 'missile'
            detection['missile_confidence'] = min(0.95, detection['confidence'] + 0.2)
            detection['missile_indicators'] = {
                'aspect_ratio': aspect_ratio,
                'is_missile_shape': is_missile_shape,
                'is_small_fast': is_small_fast_object,
                'is_high_speed': is_high_speed,
                'speed': min_distance if 'min_distance' in locals() else 0
            }
        
        return detection
    
    def get_threat_color(self, threat_level: str) -> Tuple[int, int, int]:
        """Get color for threat level visualization."""
        colors = {
            'critical': (0, 0, 139),    # Dark Red for missiles
            'high': (0, 0, 255),        # Red
            'medium': (0, 165, 255),    # Orange
            'low': (0, 255, 0)          # Green
        }
        return colors.get(threat_level, (255, 255, 255))  # White for unknown
    
    def annotate_frame(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Annotate frame with bounding boxes and threat labels.
        
        Args:
            frame: Input frame
            detections: List of detections with threat levels
            
        Returns:
            Annotated frame
        """
        annotated_frame = frame.copy()
        
        for detection in detections:
            bbox = detection['bbox']
            threat_level = detection.get('threat_level', 'unknown')
            class_name = detection['class']
            confidence = detection['confidence']
            
            # Get color based on threat level
            color = self.get_threat_color(threat_level)
            
            # Draw bounding box
            cv2.rectangle(annotated_frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), color, 2)
            
            # Create label with missile-specific info
            if class_name == 'missile' and 'missile_indicators' in detection:
                indicators = detection['missile_indicators']
                label = f"MISSILE ({threat_level.upper()}) {confidence:.2f} AR:{indicators['aspect_ratio']:.1f}"
            else:
                label = f"{class_name} ({threat_level.upper()}) {confidence:.2f}"
            
            # Draw label background
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
            cv2.rectangle(annotated_frame, 
                         (bbox[0], bbox[1] - label_size[1] - 10),
                         (bbox[0] + label_size[0], bbox[1]), 
                         color, -1)
            
            # Draw label text
            cv2.putText(annotated_frame, label, 
                       (bbox[0], bbox[1] - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return annotated_frame