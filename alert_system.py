from typing import List, Dict
from datetime import datetime
import config

class AlertSystem:
    def __init__(self):
        """Initialize the alert system."""
        self.alert_threshold = config.ALERT_THRESHOLD
        self.active_alerts = []
        self.alert_history = []
        
    def check_threats(self, detections: List[Dict]) -> Dict:
        """
        Check current detections for alert conditions.
        
        Args:
            detections: List of current detections with threat levels
            
        Returns:
            Alert information dictionary
        """
        # Count threats by level
        threat_counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        
        for detection in detections:
            threat_level = detection.get('threat_level', 'unknown')
            if threat_level in threat_counts:
                threat_counts[threat_level] += 1
        
        # Check for alert conditions
        alert_triggered = False
        alert_message = ""
        alert_level = "info"
        
        # Critical priority alerts (missiles)
        if threat_counts['critical'] > 0:
            alert_triggered = True
            alert_level = "critical"
            alert_message = f"🚀 MISSILE ALERT: {threat_counts['critical']} missile(s) detected!"
            
        # High priority alerts
        elif threat_counts['high'] > 0:
            alert_triggered = True
            alert_level = "critical"
            alert_message = f"CRITICAL: {threat_counts['high']} high-threat object(s) detected!"
            
        # Medium priority alerts
        elif threat_counts['medium'] >= self.alert_threshold:
            alert_triggered = True
            alert_level = "warning"
            alert_message = f"WARNING: {threat_counts['medium']} medium-threat objects detected (threshold: {self.alert_threshold})"
            
        # Combined threat alert
        elif (threat_counts['critical'] + threat_counts['high'] + threat_counts['medium']) >= self.alert_threshold:
            alert_triggered = True
            alert_level = "warning"
            total_threats = threat_counts['critical'] + threat_counts['high'] + threat_counts['medium']
            alert_message = f"WARNING: {total_threats} combined threats detected (threshold: {self.alert_threshold})"
        
        alert_info = {
            'triggered': alert_triggered,
            'level': alert_level,
            'message': alert_message,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'threat_counts': threat_counts,
            'total_detections': len(detections)
        }
        
        if alert_triggered:
            self.log_alert(alert_info)
            
        return alert_info
    
    def log_alert(self, alert_info: Dict):
        """Log alert to history and active alerts."""
        # Add to history
        self.alert_history.append(alert_info.copy())
        
        # Add to active alerts (remove duplicates of same level)
        self.active_alerts = [alert for alert in self.active_alerts 
                             if alert['level'] != alert_info['level']]
        self.active_alerts.append(alert_info)
        
        # Keep only recent active alerts (last 10)
        if len(self.active_alerts) > 10:
            self.active_alerts = self.active_alerts[-10:]
            
        # Print alert to console
        self.print_alert(alert_info)
    
    def print_alert(self, alert_info: Dict):
        """Print alert to console with formatting."""
        level_symbols = {
            'critical': '🚨',
            'warning': '⚠️',
            'info': 'ℹ️'
        }
        
        symbol = level_symbols.get(alert_info['level'], '❗')
        print(f"\n{symbol} THREAT ALERT {symbol}")
        print(f"Time: {alert_info['timestamp']}")
        print(f"Level: {alert_info['level'].upper()}")
        print(f"Message: {alert_info['message']}")
        print(f"Threat Breakdown: Critical={alert_info['threat_counts']['critical']}, "
              f"High={alert_info['threat_counts']['high']}, "
              f"Medium={alert_info['threat_counts']['medium']}, "
              f"Low={alert_info['threat_counts']['low']}")
        print("-" * 50)
    
    def get_active_alerts(self) -> List[Dict]:
        """Get currently active alerts."""
        return self.active_alerts.copy()
    
    def get_alert_history(self, limit: int = 50) -> List[Dict]:
        """Get alert history."""
        return self.alert_history[-limit:] if limit else self.alert_history.copy()
    
    def clear_active_alerts(self):
        """Clear all active alerts."""
        self.active_alerts.clear()
        print("All active alerts cleared.")
    
    def get_alert_summary(self) -> Dict:
        """Get summary of alert statistics."""
        if not self.alert_history:
            return {
                'total_alerts': 0,
                'critical_alerts': 0,
                'warning_alerts': 0,
                'info_alerts': 0,
                'missile_alerts': 0,
                'last_alert': None
            }
        
        level_counts = {'critical': 0, 'warning': 0, 'info': 0}
        missile_alerts = 0
        
        for alert in self.alert_history:
            level = alert.get('level', 'info')
            if level in level_counts:
                level_counts[level] += 1
            if '🚀 MISSILE ALERT' in alert.get('message', ''):
                missile_alerts += 1
        
        return {
            'total_alerts': len(self.alert_history),
            'critical_alerts': level_counts['critical'],
            'warning_alerts': level_counts['warning'],
            'info_alerts': level_counts['info'],
            'missile_alerts': missile_alerts,
            'last_alert': self.alert_history[-1]['timestamp'] if self.alert_history else None
        }