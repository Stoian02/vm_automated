# EthicalHack VM Manager

A comprehensive Python-based tool for managing ethical hacking lab virtual machines on VirtualBox. Designed specifically for PopOS/Ubuntu users taking ethical hacking courses who need to manage multiple VMs efficiently.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.8%2B-blue)

## Features

### Core VM Management
- **Create VMs**: Interactive wizard for creating VMs with custom configurations
- **Control VMs**: Start, stop, pause, resume, and delete VMs
- **Bulk Operations**: Start/stop all VMs or VM groups with one command
- **VM Status**: Real-time monitoring of VM states and resource usage

### Snapshot Management
- **Create Snapshots**: Take snapshots with custom names and descriptions
- **Restore Snapshots**: Quickly restore VMs to previous states
- **Manage Snapshots**: List and delete snapshots with timestamps
- **Automated Backups**: Create snapshots before risky operations

### Network Configuration
- **Multiple Modes**: NAT, Bridged, Host-only, Internal network support
- **Easy Switching**: Change network modes on the fly
- **Interface Detection**: Automatically detect host network interfaces
- **Isolated Labs**: Create isolated network environments for testing

### Resource Management
- **System Monitoring**: Real-time CPU, memory, and disk usage
- **Resource Allocation**: Configure RAM and CPU cores per VM
- **Usage Warnings**: Get alerts when resources are running low
- **Smart Scheduling**: Check resource availability before starting VMs

### Lab Presets
- **Pre-configured Labs**: Pentest, network analysis, and full lab setups
- **Custom Presets**: Create your own lab configurations
- **One-Click Start**: Launch entire lab environments with one command
- **Flexible Groups**: Mix and match VMs for different scenarios

### Session Logging
- **Activity Tracking**: Log all VM operations with timestamps
- **Session History**: View complete history of VM activities
- **Audit Trail**: Track when VMs were started, stopped, and modified
- **JSON Logs**: Machine-readable logs for automation

### Dual Interface
- **CLI**: Powerful command-line interface for automation and scripting
- **GUI**: User-friendly Tkinter-based graphical interface
- **Cross-Platform**: Works on PopOS, Ubuntu, and other Debian-based systems

## Requirements

- **Operating System**: PopOS 22.04+, Ubuntu 20.04+, or other Debian-based Linux
- **Python**: 3.8 or higher
- **VirtualBox**: 6.0 or higher
- **RAM**: 8GB minimum (16GB+ recommended for running multiple VMs)
- **Disk Space**: 100GB+ free space recommended

## Installation

### Quick Install

```bash
# Clone or download the repository
cd ethical_hacking_vm_manager

# Run the installation script
chmod +x install.sh
./install.sh
```

The installation script will:
1. Check system requirements
2. Install VirtualBox (if not present)
3. Install Python dependencies
4. Set up the VM Manager
5. Create necessary directories

### Manual Installation

```bash
# Install VirtualBox (if not installed)
sudo apt-get update
sudo apt-get install virtualbox virtualbox-ext-pack

# Install Python dependencies
pip3 install -r requirements.txt

# Install VM Manager
pip3 install -e .
```

### Verify Installation

```bash
# Check CLI
vmmanager --version

# Check VirtualBox
VBoxManage --version

# Test the tool
vmmanager list
```

## Usage

### Command-Line Interface (CLI)

#### Basic VM Operations

```bash
# List all VMs
vmmanager list

# Create a new VM (interactive wizard)
vmmanager create

# Start a VM
vmmanager start <vm-name>

# Start in headless mode
vmmanager start <vm-name> --headless

# Stop a VM (graceful shutdown)
vmmanager stop <vm-name>

# Force stop a VM
vmmanager stop <vm-name> --force

# Pause a VM
vmmanager pause <vm-name>

# Resume a VM
vmmanager resume <vm-name>

# Delete a VM
vmmanager delete <vm-name>

# Delete VM with files
vmmanager delete <vm-name> --delete-files
```

#### Snapshot Management

```bash
# Create a snapshot
vmmanager snapshot create <vm-name> <snapshot-name>

# Create with description
vmmanager snapshot create <vm-name> <snapshot-name> -d "Before exploit testing"

# List snapshots
vmmanager snapshot list <vm-name>

# Restore a snapshot
vmmanager snapshot restore <vm-name> <snapshot-name>

# Delete a snapshot
vmmanager snapshot delete <vm-name> <snapshot-name>
```

#### Lab Presets

```bash
# List presets
vmmanager preset list

# Create a preset
vmmanager preset create <preset-name>

# Run a preset (start all VMs in preset)
vmmanager preset run <preset-name>

# Run preset in headless mode
vmmanager preset run <preset-name> --headless

# Delete a preset
vmmanager preset delete <preset-name>
```

#### Network Configuration

```bash
# Set network mode to NAT
vmmanager network set <vm-name> nat

# Set to bridged mode
vmmanager network set <vm-name> bridged --bridge eth0

# Set to host-only
vmmanager network set <vm-name> hostonly

# Set to internal network
vmmanager network set <vm-name> internal --internal-name lab-net

# List available interfaces
vmmanager network list-interfaces
```

#### System Status

```bash
# Show system resources and all VMs
vmmanager status

# Show specific VM status
vmmanager status <vm-name>
```

#### Session Logs

```bash
# View recent logs
vmmanager logs

# View more logs
vmmanager logs --limit 50

# Filter by VM
vmmanager logs --vm <vm-name>
```

#### Special Commands

```bash
# Start all VMs
vmmanager start all

# Stop all VMs
vmmanager stop all

# Launch GUI
vmmanager gui
```

### Graphical User Interface (GUI)

Launch the GUI:

```bash
vmmanager gui
```

Or run directly:

```bash
python3 vmmanager.py gui
```

#### GUI Features:

1. **Dashboard Tab**
   - View all VMs and their status
   - Monitor system resources in real-time
   - Quick start/stop/pause/resume buttons
   - Bulk operations (start all, stop all)

2. **VM Management Tab**
   - Create new VMs with wizard
   - Configure VM resources
   - Delete VMs
   - Browse for ISO files

3. **Snapshots Tab**
   - Select VM from dropdown
   - View all snapshots
   - Create, restore, and delete snapshots
   - View snapshot details

4. **Lab Presets Tab**
   - View all presets
   - Create custom presets
   - Run presets with one click
   - Delete presets

5. **Session Logs Tab**
   - View recent activity
   - Filter logs
   - Clear display

## Common Workflows

### Workflow 1: Setting Up Kali Linux VM

```bash
# Create Kali Linux VM
vmmanager create
# Follow wizard:
# - Name: Kali-Linux
# - OS Type: Linux_64
# - Memory: 4096 MB
# - CPUs: 2
# - Disk: 80 GB
# - ISO: /path/to/kali-linux-2024.iso

# Start the VM
vmmanager start Kali-Linux

# Create initial snapshot
vmmanager snapshot create Kali-Linux "fresh-install" -d "Clean Kali installation"

# After installing tools, create another snapshot
vmmanager snapshot create Kali-Linux "tools-installed" -d "Kali with all tools"
```

### Workflow 2: Creating a Pentest Lab Preset

```bash
# Create individual VMs first (Kali + Metasploitable2)
# Then create a preset

vmmanager preset create pentest-lab
# Select VMs: Kali-Linux, Metasploitable2
# Description: Basic penetration testing lab

# Run the lab
vmmanager preset run pentest-lab
```

### Workflow 3: Safe Testing with Snapshots

```bash
# Before risky testing
vmmanager snapshot create Windows-VM "before-exploit" -d "Before testing exploit"

# Test your exploit
# If something breaks...

# Restore to previous state
vmmanager snapshot restore Windows-VM "before-exploit"
```

### Workflow 4: Network Isolation for Testing

```bash
# Create isolated internal network
vmmanager network set Kali-Linux internal --internal-name isolated-lab
vmmanager network set Windows-VM internal --internal-name isolated-lab

# Now both VMs can communicate but are isolated from host
```

### Workflow 5: Resource Management

```bash
# Check available resources
vmmanager status

# Before starting multiple VMs
vmmanager start Kali-Linux
# Wait for it to fully boot
vmmanager start Parrot-OS
# Monitor resources
vmmanager status
```

## Configuration

### Configuration Files

All configurations are stored in the `config/` directory:

- `presets.json`: Lab preset configurations
- `vm_configs.json`: VM-specific configurations
- `settings.json`: Application settings

### Default Settings

```json
{
  "default_memory": 2048,
  "default_cpus": 2,
  "default_disk_size": 50,
  "default_network_mode": "nat",
  "headless_mode": false,
  "auto_snapshot": true
}
```

### Logs

Session logs are stored in the `logs/` directory:

- `sessions.json`: Structured session data
- `activity.log`: Human-readable activity log

## Supported VM Types

The tool works with any VirtualBox-compatible VM, but is optimized for:

- **Kali Linux**: Primary penetration testing distribution
- **Parrot OS**: Security-focused Linux distribution
- **Metasploitable2**: Intentionally vulnerable VM for testing
- **Windows VMs**: Windows 7/10/11 for testing
- **Ubuntu/Debian**: General-purpose Linux VMs
- **Custom VMs**: Any OS supported by VirtualBox

## Advanced Usage

### Automation with Scripts

```bash
#!/bin/bash
# Start morning lab routine

echo "Starting pentest lab..."
vmmanager preset run pentest-lab --headless

echo "Waiting for VMs to boot..."
sleep 60

echo "Creating pre-work snapshots..."
vmmanager snapshot create Kali-Linux "morning-$(date +%Y%m%d)"
vmmanager snapshot create Metasploitable2 "morning-$(date +%Y%m%d)"

echo "Lab ready!"
```

### Integration with Other Tools

```python
# Python script example
import subprocess
import json

# Start VMs programmatically
subprocess.run(['vmmanager', 'start', 'Kali-Linux'])

# Get VM status
result = subprocess.run(['vmmanager', 'list'], capture_output=True, text=True)
print(result.stdout)
```

## Troubleshooting

### VirtualBox Not Found

```bash
# Install VirtualBox
sudo apt-get update
sudo apt-get install virtualbox

# Verify installation
VBoxManage --version
```

### Permission Issues

```bash
# Add user to vboxusers group
sudo usermod -aG vboxusers $USER

# Log out and log back in for changes to take effect
```

### VM Won't Start

```bash
# Check system resources
vmmanager status

# Check VM state
VBoxManage showvminfo <vm-name>

# Try force stop and restart
vmmanager stop <vm-name> --force
vmmanager start <vm-name>
```

### GUI Won't Launch

```bash
# Check if tkinter is installed
python3 -c "import tkinter"

# If not, install it
sudo apt-get install python3-tk

# Try launching again
vmmanager gui
```

### Import Errors

```bash
# Reinstall dependencies
pip3 install --force-reinstall -r requirements.txt

# Reinstall VM Manager
pip3 install -e .
```

## Security Considerations

- **Isolated Networks**: Use internal networks for malware testing
- **Snapshots**: Always create snapshots before risky operations
- **Resource Limits**: Set appropriate resource limits to prevent host exhaustion
- **VM Isolation**: Keep vulnerable VMs on isolated networks
- **Regular Backups**: Export important VMs regularly

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues.

### Development Setup

```bash
# Clone repository
git clone https://github.com/yourusername/ethical-hacking-vm-manager.git
cd ethical-hacking-vm-manager

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install in development mode
pip install -e .
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- VirtualBox team for the powerful virtualization platform
- Click library for excellent CLI framework
- psutil for system resource monitoring
- The ethical hacking community for inspiration

## Support

If you encounter issues or have questions:

1. Check the troubleshooting section
2. Review existing issues on GitHub
3. Create a new issue with detailed information
4. Consult the user guide in `docs/USER_GUIDE.md`

## Roadmap

Future features planned:

- [ ] Vagrant integration
- [ ] Docker container support
- [ ] Cloud VM support (AWS, Azure, GCP)
- [ ] Advanced network topologies
- [ ] Automated VM provisioning with Ansible
- [ ] Web-based GUI
- [ ] Multi-host support
- [ ] VM templates marketplace

---

**Note**: This tool is designed for educational purposes and ethical hacking practice. Always ensure you have proper authorization before conducting security testing.

**Version**: 1.0.0  
**Last Updated**: March 2026
