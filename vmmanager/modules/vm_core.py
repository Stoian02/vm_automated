"""Core VM management module - VBoxManage wrapper."""

import subprocess
import json
import os
from typing import List, Dict, Optional


class VMManager:
    """Main VM management class for VirtualBox operations."""
    
    def __init__(self):
        self.vboxmanage = self._find_vboxmanage()
        if not self.vboxmanage:
            raise EnvironmentError("VBoxManage not found. Please install VirtualBox.")
    
    def _find_vboxmanage(self) -> Optional[str]:
        """Find VBoxManage executable."""
        try:
            result = subprocess.run(['which', 'VBoxManage'], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        
        # Try common paths
        common_paths = [
            '/usr/bin/VBoxManage',
            '/usr/local/bin/VBoxManage',
        ]
        for path in common_paths:
            if os.path.exists(path):
                return path
        return None
    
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
    
    def list_vms(self) -> List[Dict[str, str]]:
        """List all VMs."""
        result = self._run_command(['list', 'vms'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to list VMs: {result.stderr}")
        
        vms = []
        for line in result.stdout.strip().split('\n'):
            if line:
                # Format: "VM Name" {UUID}
                parts = line.rsplit('{', 1)
                if len(parts) == 2:
                    name = parts[0].strip().strip('"')
                    uuid = parts[1].strip().rstrip('}')
                    vms.append({'name': name, 'uuid': uuid})
        return vms
    
    def get_vm_info(self, vm_name: str) -> Dict[str, str]:
        """Get detailed info about a VM."""
        result = self._run_command(['showvminfo', vm_name, '--machinereadable'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to get VM info: {result.stderr}")
        
        info = {}
        for line in result.stdout.strip().split('\n'):
            if '=' in line:
                key, value = line.split('=', 1)
                info[key] = value.strip('"')
        return info
    
    def get_vm_state(self, vm_name: str) -> str:
        """Get current state of a VM."""
        try:
            info = self.get_vm_info(vm_name)
            return info.get('VMState', 'unknown')
        except Exception:
            return 'unknown'
    
    def start_vm(self, vm_name: str, headless: bool = False) -> bool:
        """Start a VM."""
        vm_type = 'headless' if headless else 'gui'
        result = self._run_command(['startvm', vm_name, '--type', vm_type])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to start VM '{vm_name}': {result.stderr}")
        return True
    
    def stop_vm(self, vm_name: str, force: bool = False) -> bool:
        """Stop a VM."""
        action = 'poweroff' if force else 'acpipowerbutton'
        result = self._run_command(['controlvm', vm_name, action])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to stop VM '{vm_name}': {result.stderr}")
        return True
    
    def pause_vm(self, vm_name: str) -> bool:
        """Pause a VM."""
        result = self._run_command(['controlvm', vm_name, 'pause'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to pause VM '{vm_name}': {result.stderr}")
        return True
    
    def resume_vm(self, vm_name: str) -> bool:
        """Resume a paused VM."""
        result = self._run_command(['controlvm', vm_name, 'resume'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to resume VM '{vm_name}': {result.stderr}")
        return True
    
    def delete_vm(self, vm_name: str, delete_files: bool = True) -> bool:
        """Delete a VM."""
        args = ['unregistervm', vm_name]
        if delete_files:
            args.append('--delete')
        result = self._run_command(args)
        if result.returncode != 0:
            raise RuntimeError(f"Failed to delete VM '{vm_name}': {result.stderr}")
        return True
    
    def create_vm(self, name: str, ostype: str, memory: int, cpus: int, 
                  disk_size: int, iso_path: Optional[str] = None) -> bool:
        """Create a new VM."""
        # Create VM
        result = self._run_command(['createvm', '--name', name, '--ostype', ostype, '--register'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to create VM: {result.stderr}")
        
        try:
            # Configure VM
            self._run_command(['modifyvm', name, '--memory', str(memory), '--cpus', str(cpus)])
            
            # Create and attach hard disk
            vm_info = self.get_vm_info(name)
            vm_folder = os.path.dirname(vm_info.get('CfgFile', ''))
            disk_path = os.path.join(vm_folder, f"{name}.vdi")
            
            self._run_command(['createmedium', 'disk', '--filename', disk_path, 
                             '--size', str(disk_size * 1024), '--format', 'VDI'])
            
            self._run_command(['storagectl', name, '--name', 'SATA Controller', 
                             '--add', 'sata', '--bootable', 'on'])
            
            self._run_command(['storageattach', name, '--storagectl', 'SATA Controller',
                             '--port', '0', '--device', '0', '--type', 'hdd', '--medium', disk_path])
            
            # Add IDE controller for DVD
            self._run_command(['storagectl', name, '--name', 'IDE Controller', '--add', 'ide'])
            
            # Attach ISO if provided
            if iso_path and os.path.exists(iso_path):
                self._run_command(['storageattach', name, '--storagectl', 'IDE Controller',
                                 '--port', '0', '--device', '0', '--type', 'dvddrive', 
                                 '--medium', iso_path])
            
            # Set boot order
            self._run_command(['modifyvm', name, '--boot1', 'dvd', '--boot2', 'disk', 
                             '--boot3', 'none', '--boot4', 'none'])
            
            # Enable network (NAT by default)
            self._run_command(['modifyvm', name, '--nic1', 'nat'])
            
            return True
        except Exception as e:
            # Clean up on failure
            try:
                self.delete_vm(name, delete_files=True)
            except:
                pass
            raise RuntimeError(f"Failed to configure VM: {str(e)}")
    
    def list_ostypes(self) -> List[str]:
        """List available OS types."""
        result = self._run_command(['list', 'ostypes'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to list OS types: {result.stderr}")
        
        ostypes = []
        for line in result.stdout.strip().split('\n'):
            if line.startswith('ID:'):
                ostype = line.split(':', 1)[1].strip()
                ostypes.append(ostype)
        return ostypes
