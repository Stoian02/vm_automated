"""Network configuration module."""

import subprocess
from typing import List, Dict
from enum import Enum


class NetworkMode(Enum):
    """Network modes for VMs."""
    NAT = 'nat'
    BRIDGED = 'bridged'
    HOST_ONLY = 'hostonly'
    INTERNAL = 'intnet'
    NAT_NETWORK = 'natnetwork'


class NetworkManager:
    """Manage VM network configurations."""
    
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
    
    def set_network_mode(self, vm_name: str, adapter: int, mode: NetworkMode, 
                        bridge_adapter: str = None, internal_name: str = None) -> bool:
        """Set network mode for a VM adapter."""
        args = ['modifyvm', vm_name, f'--nic{adapter}', mode.value]
        
        if mode == NetworkMode.BRIDGED and bridge_adapter:
            args.extend([f'--bridgeadapter{adapter}', bridge_adapter])
        elif mode == NetworkMode.INTERNAL and internal_name:
            args.extend([f'--intnet{adapter}', internal_name])
        
        result = self._run_command(args)
        if result.returncode != 0:
            raise RuntimeError(f"Failed to set network mode: {result.stderr}")
        return True
    
    def get_network_config(self, vm_name: str, adapter: int = 1) -> Dict[str, str]:
        """Get network configuration for a VM adapter."""
        result = self._run_command(['showvminfo', vm_name, '--machinereadable'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to get network config: {result.stderr}")
        
        config = {}
        prefix = f'nic{adapter}'
        for line in result.stdout.strip().split('\n'):
            if '=' in line and line.startswith(prefix):
                key, value = line.split('=', 1)
                config[key] = value.strip('"')
        return config
    
    def list_host_interfaces(self) -> List[str]:
        """List host network interfaces."""
        result = self._run_command(['list', 'bridgedifs'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to list interfaces: {result.stderr}")
        
        interfaces = []
        for line in result.stdout.strip().split('\n'):
            if line.startswith('Name:'):
                interface = line.split(':', 1)[1].strip()
                interfaces.append(interface)
        return interfaces
    
    def enable_adapter(self, vm_name: str, adapter: int) -> bool:
        """Enable a network adapter."""
        result = self._run_command(['modifyvm', vm_name, f'--nic{adapter}', 'nat'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to enable adapter: {result.stderr}")
        return True
    
    def disable_adapter(self, vm_name: str, adapter: int) -> bool:
        """Disable a network adapter."""
        result = self._run_command(['modifyvm', vm_name, f'--nic{adapter}', 'none'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to disable adapter: {result.stderr}")
        return True
