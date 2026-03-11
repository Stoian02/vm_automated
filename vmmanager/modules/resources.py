"""Resource management module."""

import psutil
import subprocess
from typing import Dict, List


class ResourceManager:
    """Manage system resources and VM allocations."""
    
    def __init__(self, vboxmanage: str):
        self.vboxmanage = vboxmanage
    
    def get_system_resources(self) -> Dict[str, float]:
        """Get current system resource usage."""
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'cpu_count': psutil.cpu_count(),
            'memory_total_gb': psutil.virtual_memory().total / (1024**3),
            'memory_available_gb': psutil.virtual_memory().available / (1024**3),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_total_gb': psutil.disk_usage('/').total / (1024**3),
            'disk_free_gb': psutil.disk_usage('/').free / (1024**3),
            'disk_percent': psutil.disk_usage('/').percent
        }
    
    def check_resources_available(self, required_memory_mb: int, required_cpus: int) -> bool:
        """Check if system has enough resources."""
        resources = self.get_system_resources()
        required_memory_gb = required_memory_mb / 1024
        
        if resources['memory_available_gb'] < required_memory_gb:
            return False
        
        if resources['cpu_count'] < required_cpus:
            return False
        
        return True
    
    def get_vm_resources(self, vm_name: str) -> Dict[str, int]:
        """Get resource allocation for a VM."""
        result = subprocess.run(
            [self.vboxmanage, 'showvminfo', vm_name, '--machinereadable'],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            raise RuntimeError(f"Failed to get VM resources: {result.stderr}")
        
        resources = {'memory': 0, 'cpus': 0, 'vram': 0}
        for line in result.stdout.strip().split('\n'):
            if '=' in line:
                key, value = line.split('=', 1)
                value = value.strip('"')
                
                if key == 'memory':
                    resources['memory'] = int(value)
                elif key == 'cpus':
                    resources['cpus'] = int(value)
                elif key == 'vram':
                    resources['vram'] = int(value)
        
        return resources
    
    def set_vm_resources(self, vm_name: str, memory_mb: int = None, 
                        cpus: int = None, vram_mb: int = None) -> bool:
        """Set resource allocation for a VM."""
        args = ['modifyvm', vm_name]
        
        if memory_mb is not None:
            args.extend(['--memory', str(memory_mb)])
        
        if cpus is not None:
            args.extend(['--cpus', str(cpus)])
        
        if vram_mb is not None:
            args.extend(['--vram', str(vram_mb)])
        
        result = subprocess.run(
            [self.vboxmanage] + args,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            raise RuntimeError(f"Failed to set VM resources: {result.stderr}")
        
        return True
    
    def calculate_running_vms_resources(self, running_vms: List[str]) -> Dict[str, int]:
        """Calculate total resources used by running VMs."""
        total = {'memory': 0, 'cpus': 0}
        
        for vm_name in running_vms:
            try:
                resources = self.get_vm_resources(vm_name)
                total['memory'] += resources['memory']
                total['cpus'] += resources['cpus']
            except:
                pass
        
        return total
