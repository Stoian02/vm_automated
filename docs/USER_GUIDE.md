# EthicalHack VM Manager - User Guide

## Table of Contents

1. [Getting Started](#getting-started)
2. [Creating Your First VM](#creating-your-first-vm)
3. [Managing VMs](#managing-vms)
4. [Working with Snapshots](#working-with-snapshots)
5. [Lab Presets](#lab-presets)
6. [Network Configuration](#network-configuration)
7. [Resource Management](#resource-management)
8. [Best Practices](#best-practices)
9. [Common Scenarios](#common-scenarios)
10. [Tips and Tricks](#tips-and-tricks)

## Getting Started

### First Time Setup

After installation, verify everything is working:

```bash
# Check VM Manager is installed
vmmanager --version

# Check VirtualBox is accessible
vmmanager status

# Launch the GUI to explore
vmmanager gui
```

### Understanding the Interface

#### CLI Commands Structure

All CLI commands follow this pattern:
```
vmmanager <command> [subcommand] [options] <arguments>
```

Examples:
- `vmmanager list` - Simple command
- `vmmanager start Kali-Linux` - Command with argument
- `vmmanager start Kali-Linux --headless` - Command with option
- `vmmanager snapshot create VM-name snap-name` - Command with subcommand

#### GUI Tabs

1. **Dashboard**: Overview of all VMs and system resources
2. **VM Management**: Create and delete VMs
3. **Snapshots**: Manage VM snapshots
4. **Lab Presets**: Create and run lab configurations
5. **Session Logs**: View activity history

## Creating Your First VM

### Using the CLI

The interactive VM creation wizard makes it easy:

```bash
vmmanager create
```

You'll be prompted for:
1. **VM Name**: Choose a descriptive name (e.g., "Kali-Linux")
2. **OS Type**: Select from common types or enter custom
3. **Memory**: Amount of RAM in MB (default: 2048)
4. **CPUs**: Number of CPU cores (default: 2)
5. **Disk Size**: Hard disk size in GB (default: 50)
6. **ISO Path**: Path to your OS installation ISO

Example session:
```
=== VM Creation Wizard ===

VM Name: Kali-Linux
Select OS type: 1
Memory (MB) [2048]: 4096
CPUs [2]: 2
Disk size (GB) [50]: 80
ISO file path: /home/user/Downloads/kali-linux-2024.iso

=== VM Configuration ===
Name: Kali-Linux
OS Type: Linux_64
Memory: 4096 MB
CPUs: 2
Disk: 80 GB
ISO: /home/user/Downloads/kali-linux-2024.iso

Create VM with these settings? [y/N]: y

Creating VM...
✓ VM 'Kali-Linux' created successfully!
```

### Using the GUI

1. Open the GUI: `vmmanager gui`
2. Go to the **VM Management** tab
3. Fill in the form:
   - VM Name
   - OS Type (select from dropdown)
   - Memory (MB)
   - CPUs
   - Disk Size (GB)
   - ISO Path (use Browse button)
4. Click **Create VM**

### Recommended VM Configurations

#### Kali Linux
- Memory: 4096 MB (4 GB)
- CPUs: 2
- Disk: 80 GB
- OS Type: Linux_64

#### Parrot OS
- Memory: 4096 MB (4 GB)
- CPUs: 2
- Disk: 60 GB
- OS Type: Linux_64

#### Metasploitable2
- Memory: 1024 MB (1 GB)
- CPUs: 1
- Disk: 8 GB
- OS Type: Ubuntu_64

#### Windows 10 VM
- Memory: 4096 MB (4 GB)
- CPUs: 2
- Disk: 60 GB
- OS Type: Windows10_64

## Managing VMs

### Starting VMs

**Single VM:**
```bash
# Normal mode (with GUI)
vmmanager start Kali-Linux

# Headless mode (no GUI, saves resources)
vmmanager start Kali-Linux --headless
```

**Multiple VMs:**
```bash
# Start all VMs
vmmanager start all

# Or use a preset (see Lab Presets section)
vmmanager preset run pentest-lab
```

### Stopping VMs

**Graceful Shutdown:**
```bash
vmmanager stop Kali-Linux
```
This sends ACPI power button signal (like pressing power button).

**Force Shutdown:**
```bash
vmmanager stop Kali-Linux --force
```
This immediately powers off the VM (like pulling the plug).

⚠️ **Warning**: Force shutdown can cause data loss. Use only when necessary.

### Pausing and Resuming

Pause a VM to freeze its state and free up CPU:
```bash
vmmanager pause Kali-Linux
```

Resume a paused VM:
```bash
vmmanager resume Kali-Linux
```

### Viewing VM Status

**All VMs:**
```bash
vmmanager list
```

Output:
```
================================================================================
VM Name                        UUID                                   State
================================================================================
Kali-Linux                     {uuid-here}                           running
Metasploitable2                {uuid-here}                           poweroff
Parrot-OS                      {uuid-here}                           paused
================================================================================
```

**Detailed Status:**
```bash
vmmanager status
```

Shows:
- System resources (CPU, Memory, Disk)
- Running VMs
- Resource allocation

**Specific VM:**
```bash
vmmanager status Kali-Linux
```

### Deleting VMs

**Delete VM but keep files:**
```bash
vmmanager delete Kali-Linux
```

**Delete VM and all files:**
```bash
vmmanager delete Kali-Linux --delete-files
```

⚠️ **Warning**: Deletion is permanent! Create snapshots or backups first.

## Working with Snapshots

Snapshots are your safety net. They capture the entire VM state at a point in time.

### Why Use Snapshots?

- **Before risky operations**: Testing exploits, installing tools
- **Milestone backups**: After completing setup steps
- **Quick recovery**: Restore to working state if something breaks
- **Experimentation**: Try different approaches safely

### Creating Snapshots

**Quick snapshot:**
```bash
vmmanager snapshot create Kali-Linux fresh-install
```

**With description:**
```bash
vmmanager snapshot create Kali-Linux "tools-installed" -d "Kali with all penetration testing tools installed"
```

**Best practice naming:**
- Use descriptive names: `before-exploit`, `clean-state`, `tools-configured`
- Include dates for time-series: `backup-20240310`
- Describe the state: `fresh-install`, `mid-project`, `before-update`

### Listing Snapshots

```bash
vmmanager snapshot list Kali-Linux
```

Output:
```
=== Snapshots for Kali-Linux ===

Name: fresh-install
UUID: {uuid}
Description: Clean Kali installation
Time: 2024-03-10 10:30:00

Name: tools-installed
UUID: {uuid}
Description: Kali with all tools
Time: 2024-03-10 14:45:00
```

### Restoring Snapshots

```bash
vmmanager snapshot restore Kali-Linux fresh-install
```

⚠️ **Important**: Stop the VM before restoring a snapshot!

### Deleting Snapshots

```bash
vmmanager snapshot delete Kali-Linux old-snapshot
```

This frees up disk space but is permanent.

### Snapshot Workflow Example

```bash
# 1. Create VM
vmmanager create
# Name: TestVM, configure as needed

# 2. Start VM and install OS
vmmanager start TestVM
# Install operating system...

# 3. Snapshot after OS installation
vmmanager snapshot create TestVM "os-installed" -d "Fresh OS installation"

# 4. Install tools
# Use VM to install tools...

# 5. Snapshot after tools
vmmanager snapshot create TestVM "tools-ready" -d "All tools installed and configured"

# 6. Before risky testing
vmmanager snapshot create TestVM "before-test" -d "Before testing new exploit"

# 7. If something breaks
vmmanager snapshot restore TestVM "before-test"
```

## Lab Presets

Lab presets let you start multiple VMs together as a lab environment.

### Built-in Presets

View default presets:
```bash
vmmanager preset list
```

Default presets:
- **pentest-basic**: Kali Linux + Metasploitable2
- **network-analysis**: Kali Linux + Parrot OS
- **full-lab**: All VMs (Kali + Parrot + Metasploitable2 + Windows)

### Creating Custom Presets

**CLI Method:**
```bash
vmmanager preset create my-lab
```

You'll be prompted to:
1. Enter description
2. Select VMs to include

**Example:**
```
=== Creating Preset: my-lab ===
Description: Custom web application testing lab

Available VMs:
  1. Kali-Linux
  2. Metasploitable2
  3. Windows-VM
  4. DVWA-VM

Enter VM numbers to include (comma-separated): 1,3,4

✓ Preset 'my-lab' created with 3 VMs
```

**GUI Method:**
1. Open GUI
2. Go to **Lab Presets** tab
3. Click **Create Preset**
4. Fill in name and description
5. Select VMs from list
6. Click **Create**

### Running Presets

```bash
# Start all VMs in preset
vmmanager preset run my-lab

# Start in headless mode
vmmanager preset run my-lab --headless
```

### Managing Presets

**List all presets:**
```bash
vmmanager preset list
```

**Delete a preset:**
```bash
vmmanager preset delete old-lab
```

## Network Configuration

### Network Modes

1. **NAT (Default)**
   - VM can access internet through host
   - VM is not accessible from outside
   - Good for: Internet access, isolated testing

2. **Bridged**
   - VM gets IP on physical network
   - Accessible from other machines
   - Good for: Network testing, shared resources

3. **Host-only**
   - VM can only communicate with host
   - No internet access
   - Good for: Isolated host-VM communication

4. **Internal**
   - VMs can communicate with each other
   - No host or internet access
   - Good for: Isolated lab networks

### Changing Network Mode

**NAT:**
```bash
vmmanager network set Kali-Linux nat
```

**Bridged:**
```bash
# List available interfaces
vmmanager network list-interfaces

# Set bridged mode
vmmanager network set Kali-Linux bridged --bridge eth0
```

**Host-only:**
```bash
vmmanager network set Kali-Linux hostonly
```

**Internal (Isolated Lab):**
```bash
# Create isolated network for multiple VMs
vmmanager network set Kali-Linux internal --internal-name lab-net
vmmanager network set Target-VM internal --internal-name lab-net
```

### Common Network Scenarios

**Scenario 1: Internet Access for Kali**
```bash
vmmanager network set Kali-Linux nat
```

**Scenario 2: Isolated Pentest Lab**
```bash
# Attacker VM
vmmanager network set Kali-Linux internal --internal-name pentest-net

# Target VM
vmmanager network set Metasploitable2 internal --internal-name pentest-net

# Now they can communicate but are isolated from host/internet
```

**Scenario 3: Mixed Setup**
```bash
# Kali needs internet (adapter 1)
vmmanager network set Kali-Linux nat -a 1

# But also needs internal network (adapter 2)
# (Use VirtualBox GUI for multiple adapters)
```

## Resource Management

### Monitoring Resources

**System-wide:**
```bash
vmmanager status
```

Output:
```
=== System Resources ===
CPU Usage: 45.2%
CPU Cores: 8
Memory: 12.5 GB available / 16.0 GB total (21.9% used)
Disk: 450.3 GB free / 500.0 GB total (10.0% used)

=== Running VMs (2) ===
  Kali-Linux: 4096 MB RAM, 2 CPUs
  Metasploitable2: 1024 MB RAM, 1 CPU

Total allocated: 5120 MB RAM, 3 CPUs
```

### Resource Guidelines

**Minimum System Requirements:**
- 8 GB RAM (for 1-2 VMs)
- 4 CPU cores
- 100 GB free disk space

**Recommended:**
- 16 GB RAM (for 3-4 VMs)
- 8 CPU cores
- 250 GB free disk space

**Optimal:**
- 32 GB RAM (for 5+ VMs)
- 16 CPU cores
- 500 GB free disk space

### Resource Allocation Tips

1. **Don't over-allocate**: Leave resources for host OS
   - Reserve at least 25% RAM for host
   - Reserve at least 2 CPU cores for host

2. **Start small**: Begin with minimal resources, increase if needed
   - 2 GB RAM often sufficient for Linux VMs
   - 1-2 CPUs enough for most tasks

3. **Use headless mode**: Saves GPU/VRAM resources
   ```bash
   vmmanager start Kali-Linux --headless
   ```

4. **Stop unused VMs**: Free up resources
   ```bash
   vmmanager stop all
   ```

5. **Pause instead of stop**: Quick resume, saves state
   ```bash
   vmmanager pause Kali-Linux
   ```

## Best Practices

### 1. Snapshot Strategy

**The 3-2-1 Rule:**
- 3 types of snapshots: Initial, Configured, Working
- 2 snapshots before risky operations
- 1 snapshot after successful milestones

Example:
```bash
# Initial (right after OS install)
vmmanager snapshot create VM "initial" -d "Fresh OS"

# Configured (after setup)
vmmanager snapshot create VM "configured" -d "Tools installed"

# Before work
vmmanager snapshot create VM "before-$(date +%Y%m%d)"

# After milestone
vmmanager snapshot create VM "milestone-completed"
```

### 2. Naming Conventions

**VMs:**
- Use descriptive names: `Kali-Linux`, `Win10-Target`
- Include purpose: `DVWA-WebApp`, `Metasploit-Practice`
- Avoid spaces, use hyphens: `My-Test-VM` not `My Test VM`

**Snapshots:**
- Include date: `backup-20240310`
- Describe state: `before-exploit`, `clean-state`
- Use prefixes: `init-`, `backup-`, `milestone-`

**Presets:**
- Describe purpose: `web-pentest`, `network-lab`
- Include difficulty: `beginner-lab`, `advanced-setup`

### 3. Resource Management

**Before starting VMs:**
```bash
# Check resources
vmmanager status

# Close unnecessary applications
# Stop unused VMs
vmmanager stop <unused-vm>
```

**Monitor during operation:**
```bash
# Watch resources
watch -n 5 vmmanager status
```

### 4. Network Security

**For malware analysis:**
```bash
# Always use isolated network
vmmanager network set Analysis-VM internal --internal-name isolated
```

**For vulnerable VMs (Metasploitable, DVWA):**
```bash
# Never use bridged mode
# Use internal or host-only
vmmanager network set Metasploitable2 internal --internal-name lab-net
```

### 5. Regular Maintenance

**Weekly:**
- Delete old snapshots
- Check disk space
- Update VM tools

**Monthly:**
- Export important VMs (VirtualBox GUI)
- Clean up unused VMs
- Review and update presets

## Common Scenarios

### Scenario 1: First Pentest Lab

**Goal**: Set up Kali Linux attacking Metasploitable2

```bash
# 1. Create VMs (if not done)
# Kali: 4GB RAM, 2 CPUs, 80GB disk
# Metasploitable2: 1GB RAM, 1 CPU, 8GB disk

# 2. Set up isolated network
vmmanager network set Kali-Linux internal --internal-name pentest-lab
vmmanager network set Metasploitable2 internal --internal-name pentest-lab

# 3. Create preset
vmmanager preset create basic-pentest
# Select both VMs

# 4. Create pre-lab snapshots
vmmanager snapshot create Kali-Linux "lab-start"
vmmanager snapshot create Metasploitable2 "lab-start"

# 5. Start lab
vmmanager preset run basic-pentest

# 6. After lab, restore clean state
vmmanager snapshot restore Metasploitable2 "lab-start"
```

### Scenario 2: Testing New Exploit

```bash
# 1. Create snapshot before testing
vmmanager snapshot create Windows-Target "before-exploit-$(date +%Y%m%d)"

# 2. Start VMs
vmmanager start Kali-Linux
vmmanager start Windows-Target

# 3. Test exploit
# ... testing ...

# 4. If VM is damaged
vmmanager stop Windows-Target --force
vmmanager snapshot restore Windows-Target "before-exploit-$(date +%Y%m%d)"
vmmanager start Windows-Target
```

### Scenario 3: Comparing Different Approaches

```bash
# 1. Create snapshot
vmmanager snapshot create Target-VM "approach-test"

# 2. Try approach A
# ... testing ...
vmmanager snapshot create Target-VM "after-approach-a"

# 3. Restore and try approach B
vmmanager snapshot restore Target-VM "approach-test"
# ... testing approach B ...
vmmanager snapshot create Target-VM "after-approach-b"

# 4. Compare results
```

### Scenario 4: Daily Lab Routine

```bash
#!/bin/bash
# morning-lab.sh

echo "Starting daily pentest lab..."

# Start lab preset
vmmanager preset run daily-lab --headless

# Wait for boot
sleep 60

# Create daily snapshots
vmmanager snapshot create Kali-Linux "morning-$(date +%Y%m%d)"
vmmanager snapshot create Target-VM "morning-$(date +%Y%m%d)"

echo "Lab ready! Access VMs through RDP/SSH"
```

## Tips and Tricks

### 1. Quick VM Access

Create shell aliases:
```bash
# Add to ~/.bashrc
alias vm='vmmanager'
alias vmstart='vmmanager start'
alias vmstop='vmmanager stop'
alias vmlist='vmmanager list'
alias vmgui='vmmanager gui'

# Usage
vm list
vmstart Kali-Linux
```

### 2. Batch Operations

Start multiple specific VMs:
```bash
for vm in Kali-Linux Parrot-OS Windows-VM; do
    vmmanager start $vm --headless
done
```

### 3. Automated Snapshots

Create a cron job for regular snapshots:
```bash
# Edit crontab
crontab -e

# Add daily snapshot at 2 AM
0 2 * * * vmmanager snapshot create Kali-Linux "auto-$(date +\%Y\%m\%d)"
```

### 4. Resource Optimization

**Use headless mode for servers:**
```bash
vmmanager start Metasploitable2 --headless
# Access via SSH
```

**Pause VMs instead of stopping:**
```bash
# Pause during breaks
vmmanager pause Kali-Linux

# Resume when back
vmmanager resume Kali-Linux
```

### 5. Log Analysis

```bash
# View recent activity
vmmanager logs --limit 20

# Filter by specific VM
vmmanager logs --vm Kali-Linux

# Watch logs in real-time
tail -f logs/activity.log
```

### 6. Quick Status Check

```bash
# One-liner for running VMs
vmmanager list | grep running

# Count running VMs
vmmanager list | grep -c running
```

### 7. ISO Organization

Keep ISOs organized:
```bash
mkdir -p ~/ISOs/{kali,parrot,windows,vulnerable}
```

### 8. Export VMs for Backup

```bash
# Use VBoxManage for export
VBoxManage export Kali-Linux -o ~/Backups/kali-backup-$(date +%Y%m%d).ova

# Or create script
for vm in $(vmmanager list | awk '{print $1}'); do
    VBoxManage export $vm -o ~/Backups/${vm}-$(date +%Y%m%d).ova
done
```

### 9. Performance Tuning

```bash
# Disable 3D acceleration if not needed
VBoxManage modifyvm Kali-Linux --accelerate3d off

# Adjust video memory
VBoxManage modifyvm Kali-Linux --vram 32

# Enable PAE/NX
VBoxManage modifyvm Kali-Linux --pae on
```

### 10. Clean Up Old Snapshots

```bash
# List all snapshots
vmmanager snapshot list Kali-Linux

# Delete old ones
vmmanager snapshot delete Kali-Linux old-snapshot-name
```

## Keyboard Shortcuts (GUI)

- **Ctrl+R**: Refresh VM list
- **Ctrl+S**: Start selected VM
- **Ctrl+P**: Stop selected VM
- **Ctrl+Q**: Quit application
- **F5**: Refresh current tab

## Getting Help

**CLI Help:**
```bash
# General help
vmmanager --help

# Command-specific help
vmmanager start --help
vmmanager snapshot --help
```

**Version Info:**
```bash
vmmanager --version
```

**System Check:**
```bash
vmmanager status
```

## Conclusion

This guide covers the essential workflows for managing your ethical hacking VMs. Remember:

- **Always snapshot before risky operations**
- **Use isolated networks for vulnerable VMs**
- **Monitor system resources**
- **Keep VMs organized with good naming**
- **Regular backups of important VMs**

For more information, see:
- Main README.md
- GitHub issues
- VirtualBox documentation

Happy ethical hacking! 🔒🖥️
