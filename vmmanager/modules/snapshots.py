"""Snapshot management module."""

from typing import List, Dict
from datetime import datetime

from .base import VBoxBase


class SnapshotManager(VBoxBase):
    """Manage VM snapshots."""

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
    
    @staticmethod
    def _parse_snapshot_list(output: str) -> List[Dict[str, str]]:
        """Parse the machine-readable output of 'snapshot list'."""
        snapshots = []
        current = {}
        for line in output.strip().split('\n'):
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

    def list_snapshots(self, vm_name: str) -> List[Dict[str, str]]:
        """List all snapshots for a VM."""
        result = self._run_command(['snapshot', vm_name, 'list', '--machinereadable'])
        if result.returncode != 0:
            if 'does not have any snapshots' in result.stderr:
                return []
            raise RuntimeError(f"Failed to list snapshots: {result.stderr}")
        return self._parse_snapshot_list(result.stdout)
    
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
