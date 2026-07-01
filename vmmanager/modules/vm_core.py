"""Core VM management module - VBoxManage wrapper."""

import subprocess
import os
from typing import List, Dict, Optional

from .base import VBoxBase


class VMManager(VBoxBase):
    """Main VM management class for VirtualBox operations."""

    def __init__(self):
        vboxmanage = self._find_vboxmanage()
        if not vboxmanage:
            raise EnvironmentError("VBoxManage not found. Please install VirtualBox.")
        super().__init__(vboxmanage)

    @staticmethod
    def _find_vboxmanage() -> Optional[str]:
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

    @staticmethod
    def _parse_vm_list(output: str) -> List[Dict[str, str]]:
        """Parse the output of 'VBoxManage list vms'."""
        vms = []
        for line in output.strip().split('\n'):
            if line:
                # Format: "VM Name" {UUID}
                parts = line.rsplit('{', 1)
                if len(parts) == 2:
                    name = parts[0].strip().strip('"')
                    uuid = parts[1].strip().rstrip('}')
                    vms.append({'name': name, 'uuid': uuid})
        return vms

    def list_vms(self) -> List[Dict[str, str]]:
        """List all VMs."""
        result = self._run_command(['list', 'vms'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to list VMs: {result.stderr}")
        return self._parse_vm_list(result.stdout)

    def list_running_vms(self) -> List[str]:
        """Return the names of currently running VMs in a single call."""
        result = self._run_command(['list', 'runningvms'])
        if result.returncode != 0:
            raise RuntimeError(f"Failed to list running VMs: {result.stderr}")
        return [vm['name'] for vm in self._parse_vm_list(result.stdout)]
    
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
    
    def _run_checked(self, args: List[str], step: str) -> subprocess.CompletedProcess:
        """Run a VBoxManage command and raise if it fails."""
        result = self._run_command(args)
        if result.returncode != 0:
            raise RuntimeError(f"{step} failed: {result.stderr.strip()}")
        return result

    def create_vm(self, name: str, ostype: str, memory: int, cpus: int,
                  disk_size: int, iso_path: Optional[str] = None) -> bool:
        """Create a new VM."""
        # Create VM
        self._run_checked(
            ['createvm', '--name', name, '--ostype', ostype, '--register'],
            'Creating VM',
        )

        try:
            # Configure VM
            self._run_checked(
                ['modifyvm', name, '--memory', str(memory), '--cpus', str(cpus)],
                'Setting memory/CPUs',
            )

            # Create and attach hard disk
            vm_info = self.get_vm_info(name)
            vm_folder = os.path.dirname(vm_info.get('CfgFile', ''))
            disk_path = os.path.join(vm_folder, f"{name}.vdi")

            self._run_checked(
                ['createmedium', 'disk', '--filename', disk_path,
                 '--size', str(disk_size * 1024), '--format', 'VDI'],
                'Creating disk',
            )

            self._run_checked(
                ['storagectl', name, '--name', 'SATA Controller',
                 '--add', 'sata', '--bootable', 'on'],
                'Adding SATA controller',
            )

            self._run_checked(
                ['storageattach', name, '--storagectl', 'SATA Controller',
                 '--port', '0', '--device', '0', '--type', 'hdd', '--medium', disk_path],
                'Attaching disk',
            )

            # Add IDE controller for DVD
            self._run_checked(
                ['storagectl', name, '--name', 'IDE Controller', '--add', 'ide'],
                'Adding IDE controller',
            )

            # Attach ISO if provided
            if iso_path and os.path.exists(iso_path):
                self._run_checked(
                    ['storageattach', name, '--storagectl', 'IDE Controller',
                     '--port', '0', '--device', '0', '--type', 'dvddrive',
                     '--medium', iso_path],
                    'Attaching ISO',
                )

            # Set boot order
            self._run_checked(
                ['modifyvm', name, '--boot1', 'dvd', '--boot2', 'disk',
                 '--boot3', 'none', '--boot4', 'none'],
                'Setting boot order',
            )

            # Enable network (NAT by default)
            self._run_checked(['modifyvm', name, '--nic1', 'nat'], 'Enabling network')

            return True
        except Exception as e:
            # Clean up on failure
            try:
                self.delete_vm(name, delete_files=True)
            except Exception:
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
