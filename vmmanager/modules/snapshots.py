"""Snapshot management module."""

import subprocess
from typing import List, Dict
from datetime import datetime


class SnapshotManager:
    """Manage VM snapshots."""
    
    def __init__(self, vboxmanage: str):
        self.vboxmanage = vboxmanage
    
    def _run_command(self, args: List[str]) -> subprocess.CompletedProcess:
        """Run VBoxManage command."""
        try:
            result = subprocess.run(
                [self.vboxmanage] + args,
                capture_output=True,
                text=True,
                check=False
            )
            return result
        except Exception as e:
            raise RuntimeError(f"Failed to execute VBoxManage: {str(e)}")
    
    def create_snapshot(self, vm_name: str, snapshot_name: str, 
                       description: str = "") -> bool:
        """Create a snapshot."""
        if not description:
            description = f"Snapshot created on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        result = self._run_command(['snapshot', vm_name, 'take', snapshot_name, 
                                   '--description', description])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to create snapshot: {result.stderr}")
        return True
    
    def list_snapshots(self, vm_name: str) -> List[Dict[str, str]]:
        """List all snapshots for a VM."""
        result = self._run_command(['snapshot', vm_name, 'list', '--machinereadable'])
        if result.returncode != 0:
            if 'does not have any snapshots' in result.stderr:
                return []
            raise RuntimeError(f"Failed to list snapshots: {result.stderr}")
        
        snapshots = []
        current = {}
        for line in result.stdout.strip().split('\n'):
            if '=' in line:
                key, value = line.split('=', 1)
                value = value.strip('"')
                
                if key.startswith('SnapshotName'):
                    if current:
                        snapshots.append(current)
                    current = {'name': value}
                elif key.startswith('SnapshotUUID'):
                    current['uuid'] = value
                elif key.startswith('SnapshotDescription'):
                    current['description'] = value
                elif key.startswith('SnapshotTime'):
                    current['time'] = value
        
        if current:
            snapshots.append(current)
        
        return snapshots
    
    def restore_snapshot(self, vm_name: str, snapshot_name: str) -> bool:
        """Restore a snapshot."""
        result = self._run_command(['snapshot', vm_name, 'restore', snapshot_name])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to restore snapshot: {result.stderr}")
        return True
    
    def delete_snapshot(self, vm_name: str, snapshot_name: str) -> bool:
        """Delete a snapshot."""
        result = self._run_command(['snapshot', vm_name, 'delete', snapshot_name])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to delete snapshot: {result.stderr}")
        return True
