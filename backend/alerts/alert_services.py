import asyncio
from datetime import datetime
from .notifiers import SMSNotifier, EmailNotifier, PushNotifier

class AlertService:
    def __init__(self, db_connection):
        self.db = db_connection
        self.notifiers = [
            SMSNotifier(),
            EmailNotifier(),
            PushNotifier()
        ]
    
    async def generate_alert(self, threat_info, frame_snapshot):
        """Generate and dispatch alert"""
        alert = {
            'id': self._generate_alert_id(),
            'timestamp': datetime.now(),
            'threat_level': threat_info['threat_level'].name,
            'object_type': threat_info['object'],
            'location': threat_info['location'],
            'reasons': threat_info['reasons'],
            'snapshot_url': await self._save_snapshot(frame_snapshot),
            'status': 'ACTIVE'
        }
        
        # Save to database
        await self.db.alerts.insert_one(alert)
        
        # Send notifications based on threat level
        await self._dispatch_notifications(alert)
        
        return alert
    
    async def _dispatch_notifications(self, alert):
        """Send notifications to authorities"""
        tasks = [
            notifier.send(alert) 
            for notifier in self.notifiers
        ]
        await asyncio.gather(*tasks)