"""Session logging module."""

import json
import os
from datetime import datetime
from typing import List, Dict


class SessionLogger:
    """Log VM sessions and activities."""
    
    def __init__(self, log_dir: str = None):
        if log_dir is None:
            log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'logs')
        
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        self.session_log_file = os.path.join(self.log_dir, 'sessions.json')
        self.activity_log_file = os.path.join(self.log_dir, 'activity.log')
    
    def log_event(self, event_type: str, vm_name: str, details: Dict = None) -> None:
        """Log an event."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Log to activity file
        with open(self.activity_log_file, 'a') as f:
            log_entry = f"[{timestamp}] {event_type}: {vm_name}"
            if details:
                log_entry += f" - {json.dumps(details)}"
            f.write(log_entry + '\n')
        
        # Log to sessions JSON
        sessions = self._load_sessions()
        sessions.append({
            'timestamp': timestamp,
            'event_type': event_type,
            'vm_name': vm_name,
            'details': details or {}
        })
        self._save_sessions(sessions)
    
    def log_vm_start(self, vm_name: str, headless: bool = False) -> None:
        """Log VM start event."""
        self.log_event('VM_START', vm_name, {'headless': headless})
    
    def log_vm_stop(self, vm_name: str, forced: bool = False) -> None:
        """Log VM stop event."""
        self.log_event('VM_STOP', vm_name, {'forced': forced})
    
    def log_vm_created(self, vm_name: str, config: Dict) -> None:
        """Log VM creation event."""
        self.log_event('VM_CREATED', vm_name, config)
    
    def log_vm_deleted(self, vm_name: str) -> None:
        """Log VM deletion event."""
        self.log_event('VM_DELETED', vm_name)
    
    def log_snapshot_created(self, vm_name: str, snapshot_name: str) -> None:
        """Log snapshot creation event."""
        self.log_event('SNAPSHOT_CREATED', vm_name, {'snapshot_name': snapshot_name})
    
    def log_snapshot_restored(self, vm_name: str, snapshot_name: str) -> None:
        """Log snapshot restore event."""
        self.log_event('SNAPSHOT_RESTORED', vm_name, {'snapshot_name': snapshot_name})
    
    def get_recent_sessions(self, limit: int = 50) -> List[Dict]:
        """Get recent session logs."""
        sessions = self._load_sessions()
        return sessions[-limit:]
    
    def get_vm_history(self, vm_name: str) -> List[Dict]:
        """Get history for a specific VM."""
        sessions = self._load_sessions()
        return [s for s in sessions if s['vm_name'] == vm_name]
    
    def _load_sessions(self) -> List[Dict]:
        """Load sessions from JSON file."""
        if not os.path.exists(self.session_log_file):
            return []
        
        try:
            with open(self.session_log_file, 'r') as f:
                return json.load(f)
        except:
            return []
    
    def _save_sessions(self, sessions: List[Dict]) -> None:
        """Save sessions to JSON file."""
        with open(self.session_log_file, 'w') as f:
            json.dump(sessions, f, indent=2)
