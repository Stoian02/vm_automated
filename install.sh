#!/bin/bash

# EthicalHack VM Manager Installation Script for PopOS/Ubuntu

set -e

echo "====================================="
echo "EthicalHack VM Manager - Installation"
echo "====================================="
echo ""

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "Error: This script is designed for Linux systems."
    exit 1
fi

# Check for root/sudo
if [ "$EUID" -ne 0 ]; then
    echo "This script requires sudo privileges. You may be prompted for your password."
    SUDO="sudo"
else
    SUDO=""
fi

echo "[1/5] Checking system requirements..."

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1-2)
echo "  ✓ Found Python $PYTHON_VERSION"

# Check for pip
if ! command -v pip3 &> /dev/null; then
    echo "  Installing pip..."
    $SUDO apt-get update
    $SUDO apt-get install -y python3-pip
fi
echo "  ✓ pip is available"

echo ""
echo "[2/5] Checking VirtualBox installation..."

# Check for VirtualBox
if ! command -v VBoxManage &> /dev/null; then
    echo "  VirtualBox is not installed."
    read -p "  Would you like to install VirtualBox now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "  Installing VirtualBox..."
        $SUDO apt-get update
        $SUDO apt-get install -y virtualbox virtualbox-dkms linux-headers-$(uname -r)
        echo "  Building VirtualBox kernel modules..."
        $SUDO /sbin/vboxconfig
        echo "  ✓ VirtualBox installed"
    else
        echo "  Warning: VirtualBox is required for this tool to work."
        echo "  Please install VirtualBox manually and run this script again."
        exit 1
    fi
else
    VBOX_VERSION=$(VBoxManage --version | cut -d'r' -f1)
    echo "  ✓ Found VirtualBox $VBOX_VERSION"
    
    # Check if kernel modules are loaded
    if ! lsmod | grep -q vboxdrv; then
        echo "  VirtualBox kernel modules not loaded. Rebuilding..."
        $SUDO apt-get install -y virtualbox-dkms linux-headers-$(uname -r)
        $SUDO /sbin/vboxconfig
        echo "  ✓ Kernel modules rebuilt"
    fi
fi

echo ""
echo "[3/5] Setting up Python virtual environment..."

# Check for uv, install if not present
if ! command -v uv &> /dev/null; then
    echo "  Installing uv (fast Python package installer)..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    # Recent uv installs to ~/.local/bin (older builds used ~/.cargo/bin)
    export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
fi

# Create virtual environment with uv
if [ ! -d "venv" ]; then
    echo "  Creating virtual environment..."
    uv venv venv
else
    echo "  ✓ Virtual environment already exists"
fi

echo ""
echo "[4/5] Installing Python dependencies..."
echo "  Installing dependencies in virtual environment..."
# 'uv venv' does not ship pip, so install with uv into the venv's interpreter.
uv pip install --python ./venv/bin/python -r requirements.txt
echo "  ✓ Dependencies installed"

echo "  Installing VM Manager..."
uv pip install --python ./venv/bin/python -e .
echo "  ✓ VM Manager installed"

echo ""
echo "[5/5] Setting up directories..."
mkdir -p config logs
echo "  ✓ Directories created"

# Create activation helper script
cat > vmmanager.sh << 'EOF'
#!/bin/bash
# VM Manager launcher script
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
source "$SCRIPT_DIR/venv/bin/activate"
exec python -m vmmanager.cli "$@"
EOF
chmod +x vmmanager.sh

echo ""
echo "====================================="
echo "Installation completed successfully!"
echo "====================================="
echo ""
echo "Quick Start:"
echo "  Option 1 - Using the launcher script:"
echo "    ./vmmanager.sh --help"
echo "    ./vmmanager.sh gui"
echo "    ./vmmanager.sh create"
echo ""
echo "  Option 2 - Activating virtual environment:"
echo "    source venv/bin/activate"
echo "    vmmanager --help"
echo "    vmmanager gui"
echo "    vmmanager create"
echo "    deactivate  # when done"
echo ""
echo "For more information, see the README.md file."
echo ""
