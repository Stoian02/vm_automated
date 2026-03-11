# Quick Start Guide

## Installation (5 minutes)

```bash
# 1. Navigate to the project directory
cd ethical_hacking_vm_manager

# 2. Run installation script
chmod +x install.sh
./install.sh

# 3. Verify installation
vmmanager --version
```

## Create Your First VM (10 minutes)

```bash
# Start the interactive wizard
vmmanager create

# Or use the GUI
vmmanager gui
```

### Example: Creating Kali Linux VM

1. **Get Kali Linux ISO**: Download from https://www.kali.org/get-kali/
2. **Run wizard**:
   ```
   vmmanager create
   ```
3. **Enter details**:
   - Name: `Kali-Linux`
   - OS Type: Select `1` (Linux_64)
   - Memory: `4096` MB
   - CPUs: `2`
   - Disk: `80` GB
   - ISO Path: `/home/user/Downloads/kali-linux-2024.iso`
4. **Confirm**: Press `y` to create

## Start Your VM (1 minute)

```bash
# Start the VM
vmmanager start Kali-Linux

# Or start in headless mode (no GUI)
vmmanager start Kali-Linux --headless
```

## Create a Snapshot (30 seconds)

```bash
vmmanager snapshot create Kali-Linux "fresh-install"
```

## Set Up Your First Lab (15 minutes)

### Step 1: Create VMs
```bash
# Create Kali Linux (attacker)
vmmanager create
# Name: Kali-Linux, Memory: 4096, CPUs: 2, Disk: 80 GB

# Create Metasploitable2 (target)
vmmanager create
# Name: Metasploitable2, Memory: 1024, CPUs: 1, Disk: 8 GB
```

### Step 2: Configure Isolated Network
```bash
# Set both VMs to internal network
vmmanager network set Kali-Linux internal --internal-name pentest-lab
vmmanager network set Metasploitable2 internal --internal-name pentest-lab
```

### Step 3: Create Lab Preset
```bash
vmmanager preset create my-first-lab
# Select both VMs
```

### Step 4: Start Lab
```bash
vmmanager preset run my-first-lab
```

## Essential Commands

### VM Management
```bash
vmmanager list                    # List all VMs
vmmanager start <vm-name>        # Start a VM
vmmanager stop <vm-name>         # Stop a VM
vmmanager status                 # Show system resources
```

### Snapshots
```bash
vmmanager snapshot create <vm> <name>     # Create snapshot
vmmanager snapshot list <vm>              # List snapshots
vmmanager snapshot restore <vm> <name>    # Restore snapshot
```

### Presets
```bash
vmmanager preset list             # List presets
vmmanager preset run <name>      # Run a preset
```

### GUI
```bash
vmmanager gui                    # Launch graphical interface
```

## Common Workflows

### Daily Lab Routine
```bash
# Morning: Start lab
vmmanager preset run pentest-lab

# Evening: Stop all VMs
vmmanager stop all
```

### Before Risky Testing
```bash
# Create snapshot
vmmanager snapshot create Target-VM "before-test"

# Do testing...

# If something breaks, restore
vmmanager snapshot restore Target-VM "before-test"
```

## Troubleshooting

### VM Won't Start
```bash
# Check resources
vmmanager status

# Force stop and restart
vmmanager stop <vm-name> --force
vmmanager start <vm-name>
```

### Check VirtualBox
```bash
VBoxManage --version
```

### View Logs
```bash
vmmanager logs --limit 20
```

## Next Steps

1. **Read the User Guide**: `docs/USER_GUIDE.md`
2. **Explore GUI features**: `vmmanager gui`
3. **Create custom presets**: `vmmanager preset create`
4. **Set up automated snapshots**: See User Guide
5. **Configure networks**: See Network Configuration section

## Getting Help

```bash
# Command help
vmmanager --help
vmmanager start --help

# Full documentation
cat README.md
cat docs/USER_GUIDE.md
```

## Resources

- **Kali Linux**: https://www.kali.org/
- **Metasploitable2**: https://sourceforge.net/projects/metasploitable/
- **Parrot OS**: https://www.parrotsec.org/
- **DVWA**: https://github.com/digininja/DVWA
- **VirtualBox**: https://www.virtualbox.org/

---

**You're all set! Start hacking ethically! 🔒**
