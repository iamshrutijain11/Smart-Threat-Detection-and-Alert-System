from enum import Enum
from datetime import datetime, timedelta

class ThreatLevel(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class ThreatAnalyzer:
    def __init__(self):
        self.threat_rules = {
            'unattended_bag': {'base_level': ThreatLevel.MEDIUM, 'time_threshold': 60},
            'knife': {'base_level': ThreatLevel.HIGH},
            'suspicious_behavior': {'base_level': ThreatLevel.MEDIUM}
        }
    
    def analyze(self, detection, tracking_data):
        """Analyze threat level based on detection and context"""
        threat_info = {
            'object': detection['label'],
            'location': detection['bbox'],
            'timestamp': datetime.now(),
            'threat_level': ThreatLevel.LOW,
            'reasons': []
        }
        
        # Rule-based analysis
        if detection['label'] in ['backpack', 'suitcase', 'handbag']:
            if self._is_unattended(tracking_data):
                threat_info['threat_level'] = ThreatLevel.HIGH
                threat_info['reasons'].append('Unattended object detected')
        
        if detection['label'] in ['knife', 'scissors']:
            threat_info['threat_level'] = ThreatLevel.CRITICAL
            threat_info['reasons'].append('Restricted object detected')
        
        return threat_info
    
    def _is_unattended(self, tracking_data, threshold_seconds=60):
        """Check if object has been stationary for too long"""
        # Implementation logic
        pass