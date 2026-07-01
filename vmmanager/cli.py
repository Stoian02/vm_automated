"""Command-line interface for VM Manager."""

import click
import sys
import os
from . import __version__
from .modules.vm_core import VMManager
from .modules.snapshots import SnapshotManager
from .modules.network import NetworkManager, NetworkMode
from .modules.resources import ResourceManager
from .modules.logging_manager import SessionLogger
from .modules.config_manager import ConfigManager


# Global instances
vm_manager = None
snapshot_manager = None
network_manager = None
resource_manager = None
logger = None
config_manager = None


def init_managers():
    """Initialize all manager instances."""
    global vm_manager, snapshot_manager, network_manager, resource_manager, logger, config_manager
    
    try:
        vm_manager = VMManager()
        snapshot_manager = SnapshotManager(vm_manager.vboxmanage)
        network_manager = NetworkManager(vm_manager.vboxmanage)
        resource_manager = ResourceManager(vm_manager.vboxmanage)
        logger = SessionLogger()
        config_manager = ConfigManager()
    except Exception as e:
        click.echo(f"Error initializing VM Manager: {str(e)}", err=True)
        sys.exit(1)


def _confirm_resources(required_mb: int, label: str) -> bool:
    """Warn if starting/creating would over-allocate host RAM; ask to continue.

    Returns True if it's safe to proceed (enough memory, or user confirmed).
    """
    try:
        available_mb = resource_manager.get_available_memory_mb()
    except Exception:
        # If we can't determine host memory, don't block the operation.
        return True

    if required_mb <= available_mb:
        return True

    click.echo(
        f"⚠ Warning: {label} needs {required_mb} MB RAM but only "
        f"{available_mb:.0f} MB is available on the host."
    )
    return click.confirm("Continue anyway?", default=False)


@click.group()
@click.version_option(version=__version__)
def cli():
    """EthicalHack VM Manager - Manage your ethical hacking lab VMs."""
    init_managers()


# VM Management Commands
def _start_one(vm_name, headless, running, indent=""):
    """Start a single VM, skipping it if already running or short on RAM.

    `running` is a set of already-running VM names, updated in place.
    """
    if vm_name in running:
        click.echo(f"{indent}• Skipped (already running): {vm_name}")
        return

    try:
        required_mb = resource_manager.get_vm_resources(vm_name)['memory']
    except Exception:
        required_mb = 0

    if required_mb and not _confirm_resources(required_mb, vm_name):
        click.echo(f"{indent}• Skipped: {vm_name}")
        return

    try:
        click.echo(f"{indent}Starting VM: {vm_name}")
        vm_manager.start_vm(vm_name, headless)
        logger.log_vm_start(vm_name, headless)
        running.add(vm_name)
        click.echo(f"{indent}✓ Started: {vm_name}")
    except Exception as e:
        click.echo(f"{indent}✗ Failed to start {vm_name}: {str(e)}", err=True)


@cli.command()
@click.option('--headless', is_flag=True, help='Start in headless mode')
@click.argument('vm_name')
def start(vm_name, headless):
    """Start a VM."""
    try:
        running = set(vm_manager.list_running_vms())

        if vm_name == 'all':
            for vm in vm_manager.list_vms():
                _start_one(vm['name'], headless, running)
        else:
            preset = config_manager.get_preset(vm_name)
            if preset:
                click.echo(f"Starting preset: {vm_name}")
                for vm in preset['vms']:
                    _start_one(vm, headless, running, indent="  ")
            else:
                _start_one(vm_name, headless, running)
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--force', is_flag=True, help='Force shutdown (power off)')
@click.argument('vm_name')
def stop(vm_name, force):
    """Stop a VM."""
    try:
        running = set(vm_manager.list_running_vms())

        if vm_name == 'all':
            for vm in running:
                try:
                    click.echo(f"Stopping VM: {vm}")
                    vm_manager.stop_vm(vm, force)
                    logger.log_vm_stop(vm, force)
                    click.echo(f"✓ Stopped: {vm}")
                except Exception as e:
                    click.echo(f"✗ Failed to stop {vm}: {str(e)}", err=True)
        else:
            preset = config_manager.get_preset(vm_name)
            if preset:
                click.echo(f"Stopping preset: {vm_name}")
                for vm in preset['vms']:
                    if vm not in running:
                        click.echo(f"  • Skipped (not running): {vm}")
                        continue
                    try:
                        click.echo(f"  Stopping VM: {vm}")
                        vm_manager.stop_vm(vm, force)
                        logger.log_vm_stop(vm, force)
                        click.echo(f"  ✓ Stopped: {vm}")
                    except Exception as e:
                        click.echo(f"  ✗ Failed to stop {vm}: {str(e)}", err=True)
            else:
                click.echo(f"Stopping VM: {vm_name}")
                vm_manager.stop_vm(vm_name, force)
                logger.log_vm_stop(vm_name, force)
                click.echo(f"✓ VM '{vm_name}' stopped successfully")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('vm_name')
def pause(vm_name):
    """Pause a running VM."""
    try:
        vm_manager.pause_vm(vm_name)
        logger.log_event('VM_PAUSE', vm_name)
        click.echo(f"✓ VM '{vm_name}' paused successfully")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('vm_name')
def resume(vm_name):
    """Resume a paused VM."""
    try:
        vm_manager.resume_vm(vm_name)
        logger.log_event('VM_RESUME', vm_name)
        click.echo(f"✓ VM '{vm_name}' resumed successfully")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--delete-files', is_flag=True, help='Delete VM files')
@click.confirmation_option(prompt='Are you sure you want to delete this VM?')
@click.argument('vm_name')
def delete(vm_name, delete_files):
    """Delete a VM."""
    try:
        vm_manager.delete_vm(vm_name, delete_files)
        logger.log_vm_deleted(vm_name)
        click.echo(f"✓ VM '{vm_name}' deleted successfully")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def list():
    """List all VMs and their status."""
    try:
        vms = vm_manager.list_vms()
        if not vms:
            click.echo("No VMs found.")
            return
        
        click.echo("\n" + "="*80)
        click.echo(f"{'VM Name':<30} {'UUID':<38} {'State':<12}")
        click.echo("="*80)
        
        for vm in vms:
            state = vm_manager.get_vm_state(vm['name'])
            click.echo(f"{vm['name']:<30} {vm['uuid']:<38} {state:<12}")
        
        click.echo("="*80 + "\n")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def create():
    """Interactive VM creation wizard."""
    try:
        click.echo("\n=== VM Creation Wizard ===\n")
        
        # Get VM name
        name = click.prompt("VM Name")
        
        # Show common OS types
        click.echo("\nCommon OS Types:")
        click.echo("  1. Linux_64 (Kali Linux, Parrot OS)")
        click.echo("  2. Ubuntu_64")
        click.echo("  3. Windows10_64")
        click.echo("  4. Windows7_64")
        click.echo("  5. Debian_64")
        click.echo("  6. Other (custom)")
        
        os_choice = click.prompt("Select OS type", type=int, default=1)
        
        os_types = {
            1: 'Linux_64',
            2: 'Ubuntu_64',
            3: 'Windows10_64',
            4: 'Windows7_64',
            5: 'Debian_64'
        }
        
        if os_choice == 6:
            ostype = click.prompt("Enter OS type")
        else:
            ostype = os_types.get(os_choice, 'Linux_64')
        
        # Get resources (defaults come from settings.json)
        settings = config_manager.get_settings()
        memory = click.prompt("Memory (MB)", type=int,
                              default=settings.get('default_memory', 2048))
        cpus = click.prompt("CPUs", type=int,
                           default=settings.get('default_cpus', 2))
        disk_size = click.prompt("Disk size (GB)", type=int,
                               default=settings.get('default_disk_size', 50))
        
        # Get ISO path
        iso_path = click.prompt("ISO file path (leave empty to skip)", default='', show_default=False)
        if iso_path and not os.path.exists(iso_path):
            click.echo(f"Warning: ISO file not found at {iso_path}")
            if not click.confirm("Continue without ISO?"):
                return
            iso_path = None
        
        # Confirm
        click.echo("\n=== VM Configuration ===")
        click.echo(f"Name: {name}")
        click.echo(f"OS Type: {ostype}")
        click.echo(f"Memory: {memory} MB")
        click.echo(f"CPUs: {cpus}")
        click.echo(f"Disk: {disk_size} GB")
        click.echo(f"ISO: {iso_path or 'None'}")
        
        if not click.confirm("\nCreate VM with these settings?"):
            click.echo("VM creation cancelled.")
            return

        # Warn if the VM's memory would exceed available host RAM
        if not _confirm_resources(memory, name):
            click.echo("VM creation cancelled.")
            return

        # Create VM
        click.echo("\nCreating VM...")
        vm_manager.create_vm(name, ostype, memory, cpus, disk_size, iso_path)
        
        # Save config
        config = {
            'ostype': ostype,
            'memory': memory,
            'cpus': cpus,
            'disk_size': disk_size,
            'iso_path': iso_path
        }
        config_manager.save_vm_config(name, config)
        logger.log_vm_created(name, config)
        
        click.echo(f"\n✓ VM '{name}' created successfully!")
    except Exception as e:
        click.echo(f"\n✗ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('vm_name', required=False)
def status(vm_name):
    """Show system resources and VM status."""
    try:
        # Show system resources
        resources = resource_manager.get_system_resources()
        
        click.echo("\n=== System Resources ===")
        click.echo(f"CPU Usage: {resources['cpu_percent']:.1f}%")
        click.echo(f"CPU Cores: {resources['cpu_count']}")
        click.echo(f"Memory: {resources['memory_available_gb']:.1f} GB available / {resources['memory_total_gb']:.1f} GB total ({resources['memory_percent']:.1f}% used)")
        click.echo(f"Disk: {resources['disk_free_gb']:.1f} GB free / {resources['disk_total_gb']:.1f} GB total ({resources['disk_percent']:.1f}% used)")
        
        # Show VM status
        if vm_name:
            info = vm_manager.get_vm_info(vm_name)
            vm_resources = resource_manager.get_vm_resources(vm_name)
            
            click.echo(f"\n=== VM: {vm_name} ===")
            click.echo(f"State: {info.get('VMState', 'unknown')}")
            click.echo(f"Memory: {vm_resources['memory']} MB")
            click.echo(f"CPUs: {vm_resources['cpus']}")
            click.echo(f"VRAM: {vm_resources['vram']} MB")
        else:
            # Show all running VMs (single VBoxManage call)
            running_vms = vm_manager.list_running_vms()

            if running_vms:
                click.echo(f"\n=== Running VMs ({len(running_vms)}) ===")
                total = resource_manager.calculate_running_vms_resources(running_vms)
                for vm in running_vms:
                    vm_res = resource_manager.get_vm_resources(vm)
                    click.echo(f"  {vm}: {vm_res['memory']} MB RAM, {vm_res['cpus']} CPUs")
                click.echo(f"\nTotal allocated: {total['memory']} MB RAM, {total['cpus']} CPUs")
        
        click.echo()
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


# Snapshot Commands
@cli.group()
def snapshot():
    """Manage VM snapshots."""
    pass


@snapshot.command(name='create')
@click.option('--description', '-d', help='Snapshot description')
@click.argument('vm_name')
@click.argument('snapshot_name')
def snapshot_create(vm_name, snapshot_name, description):
    """Create a VM snapshot."""
    try:
        snapshot_manager.create_snapshot(vm_name, snapshot_name, description or "")
        logger.log_snapshot_created(vm_name, snapshot_name)
        click.echo(f"✓ Snapshot '{snapshot_name}' created for VM '{vm_name}'")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@snapshot.command(name='list')
@click.argument('vm_name')
def snapshot_list(vm_name):
    """List snapshots for a VM."""
    try:
        snapshots = snapshot_manager.list_snapshots(vm_name)
        if not snapshots:
            click.echo(f"No snapshots found for VM '{vm_name}'")
            return
        
        click.echo(f"\n=== Snapshots for {vm_name} ===")
        for snap in snapshots:
            click.echo(f"\nName: {snap['name']}")
            click.echo(f"UUID: {snap.get('uuid', 'N/A')}")
            click.echo(f"Description: {snap.get('description', 'N/A')}")
            click.echo(f"Time: {snap.get('time', 'N/A')}")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@snapshot.command(name='restore')
@click.argument('vm_name')
@click.argument('snapshot_name')
def snapshot_restore(vm_name, snapshot_name):
    """Restore a VM snapshot."""
    try:
        snapshot_manager.restore_snapshot(vm_name, snapshot_name)
        logger.log_snapshot_restored(vm_name, snapshot_name)
        click.echo(f"✓ Snapshot '{snapshot_name}' restored for VM '{vm_name}'")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@snapshot.command(name='delete')
@click.confirmation_option(prompt='Are you sure you want to delete this snapshot?')
@click.argument('vm_name')
@click.argument('snapshot_name')
def snapshot_delete(vm_name, snapshot_name):
    """Delete a VM snapshot."""
    try:
        snapshot_manager.delete_snapshot(vm_name, snapshot_name)
        logger.log_event('SNAPSHOT_DELETED', vm_name, {'snapshot_name': snapshot_name})
        click.echo(f"✓ Snapshot '{snapshot_name}' deleted from VM '{vm_name}'")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


# Preset Commands
@cli.group()
def preset():
    """Manage lab presets."""
    pass


@preset.command(name='create')
@click.argument('preset_name')
def preset_create(preset_name):
    """Create a new lab preset."""
    try:
        click.echo(f"\n=== Creating Preset: {preset_name} ===")
        description = click.prompt("Description")
        
        # Get available VMs
        vms = vm_manager.list_vms()
        if not vms:
            click.echo("No VMs available. Create VMs first.")
            return
        
        click.echo("\nAvailable VMs:")
        for i, vm in enumerate(vms, 1):
            click.echo(f"  {i}. {vm['name']}")
        
        click.echo("\nEnter VM numbers to include (comma-separated):")
        vm_nums = click.prompt("VMs", type=str)
        
        selected_vms = []
        for num in vm_nums.split(','):
            try:
                idx = int(num.strip()) - 1
                if 0 <= idx < len(vms):
                    selected_vms.append(vms[idx]['name'])
            except ValueError:
                pass
        
        if not selected_vms:
            click.echo("No valid VMs selected.")
            return
        
        config_manager.create_preset(preset_name, description, selected_vms)
        click.echo(f"\n✓ Preset '{preset_name}' created with {len(selected_vms)} VMs")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@preset.command(name='list')
def preset_list():
    """List all lab presets."""
    try:
        presets = config_manager.list_presets()
        if not presets:
            click.echo("No presets found.")
            return
        
        click.echo("\n=== Lab Presets ===")
        for name, preset in presets.items():
            click.echo(f"\n{name}:")
            click.echo(f"  Description: {preset['description']}")
            click.echo(f"  VMs: {', '.join(preset['vms'])}")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@preset.command(name='run')
@click.option('--headless', is_flag=True, help='Start in headless mode')
@click.argument('preset_name')
def preset_run(preset_name, headless):
    """Run a lab preset (start all VMs in preset)."""
    try:
        preset = config_manager.get_preset(preset_name)
        if not preset:
            click.echo(f"Preset '{preset_name}' not found.")
            sys.exit(1)
        
        click.echo(f"Starting preset: {preset_name}")
        click.echo(f"Description: {preset['description']}\n")

        running = set(vm_manager.list_running_vms())
        for vm in preset['vms']:
            _start_one(vm, headless, running)
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@preset.command(name='delete')
@click.confirmation_option(prompt='Are you sure you want to delete this preset?')
@click.argument('preset_name')
def preset_delete(preset_name):
    """Delete a lab preset."""
    try:
        if config_manager.delete_preset(preset_name):
            click.echo(f"✓ Preset '{preset_name}' deleted")
        else:
            click.echo(f"Preset '{preset_name}' not found")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


# Network Commands
@cli.group()
def network():
    """Manage VM network settings."""
    pass


@network.command(name='set')
@click.argument('vm_name')
@click.argument('mode', type=click.Choice(['nat', 'bridged', 'hostonly', 'internal']))
@click.option('--adapter', '-a', type=int, default=1, help='Network adapter number')
@click.option('--bridge', help='Bridge adapter name (for bridged mode)')
@click.option('--internal-name', help='Internal network name (for internal mode)')
def network_set(vm_name, mode, adapter, bridge, internal_name):
    """Set network mode for a VM."""
    try:
        mode_map = {
            'nat': NetworkMode.NAT,
            'bridged': NetworkMode.BRIDGED,
            'hostonly': NetworkMode.HOST_ONLY,
            'internal': NetworkMode.INTERNAL
        }
        
        network_manager.set_network_mode(
            vm_name, adapter, mode_map[mode],
            bridge_adapter=bridge,
            internal_name=internal_name
        )
        logger.log_event('NETWORK_CONFIG', vm_name, {'mode': mode, 'adapter': adapter})
        click.echo(f"✓ Network adapter {adapter} set to {mode} mode for VM '{vm_name}'")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


@network.command(name='list-interfaces')
def network_list_interfaces():
    """List available host network interfaces."""
    try:
        interfaces = network_manager.list_host_interfaces()
        click.echo("\n=== Host Network Interfaces ===")
        for interface in interfaces:
            click.echo(f"  {interface}")
        click.echo()
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


# Logs Command
@cli.command()
@click.option('--limit', '-l', type=int, default=20, help='Number of recent logs to show')
@click.option('--vm', help='Filter by VM name')
def logs(limit, vm):
    """Show session logs."""
    try:
        if vm:
            sessions = logger.get_vm_history(vm)
        else:
            sessions = logger.get_recent_sessions(limit)
        
        if not sessions:
            click.echo("No logs found.")
            return
        
        click.echo("\n=== Session Logs ===")
        for session in sessions[-limit:]:
            click.echo(f"\n[{session['timestamp']}] {session['event_type']}")
            click.echo(f"  VM: {session['vm_name']}")
            if session.get('details'):
                for key, value in session['details'].items():
                    click.echo(f"  {key}: {value}")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)


# GUI Command
@cli.command()
def gui():
    """Launch GUI interface."""
    try:
        from .gui.main_window import VMManagerGUI
        app = VMManagerGUI()
        app.run()
    except Exception as e:
        click.echo(f"✗ Error launching GUI: {str(e)}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    cli()
