"""Service layer shared by the CLI and GUI front-ends.

Owns the manager instances (constructed once, with a single error path) and
provides the business logic both front-ends need, so behaviour like logging and
resource lookups stays consistent regardless of how the tool is driven.
"""

from typing import Set

from .modules.config_manager import ConfigManager
from .modules.logging_manager import SessionLogger
from .modules.network import NetworkManager
from .modules.resources import ResourceManager
from .modules.snapshots import SnapshotManager
from .modules.vm_core import VMManager


class VMManagerApp:
    """Facade holding all managers and cross-cutting operations."""

    def __init__(self):
        self.vm = VMManager()
        self.snapshots = SnapshotManager(self.vm.vboxmanage)
        self.network = NetworkManager(self.vm.vboxmanage)
        self.resources = ResourceManager(self.vm.vboxmanage)
        self.logger = SessionLogger()
        self.config = ConfigManager()

    # --- resource / state helpers -------------------------------------------
    def running_vms(self) -> Set[str]:
        """Names of currently running VMs (single VBoxManage call)."""
        return set(self.vm.list_running_vms())

    def available_memory_mb(self) -> float:
        """Currently available host memory in MB."""
        return self.resources.get_available_memory_mb()

    def required_memory_mb(self, vm_name: str) -> int:
        """Memory a VM is configured to use, or 0 if it can't be read."""
        try:
            return self.resources.get_vm_resources(vm_name)['memory']
        except Exception:
            return 0

    # --- actions (side effects + logging) -----------------------------------
    def start(self, vm_name: str, headless: bool = False) -> None:
        """Start a VM and log it."""
        self.vm.start_vm(vm_name, headless)
        self.logger.log_vm_start(vm_name, headless)

    def stop(self, vm_name: str, force: bool = False) -> None:
        """Stop a VM and log it."""
        self.vm.stop_vm(vm_name, force)
        self.logger.log_vm_stop(vm_name, force)
