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
        $SUDO apt-get install -y virtualbox virtualbox-ext-pack
        echo "  ✓ VirtualBox installed"
    else
        echo "  Warning: VirtualBox is required for this tool to work."
        echo "  Please install VirtualBox manually and run this script again."
        exit 1
    fi
else
    VBOX_VERSION=$(VBoxManage --version | cut -d'r' -f1)
    echo "  ✓ Found VirtualBox $VBOX_VERSION"
fi

echo ""
echo "[3/5] Installing Python dependencies..."
pip3 install --user -r requirements.txt
echo "  ✓ Dependencies installed"

echo ""
echo "[4/5] Installing VM Manager..."
pip3 install --user -e .
echo "  ✓ VM Manager installed"

echo ""
echo "[5/5] Setting up directories..."
mkdir -p config logs
echo "  ✓ Directories created"

echo ""
echo "====================================="
echo "Installation completed successfully!"
echo "====================================="
echo ""
echo "Quick Start:"
echo "  - Run CLI: vmmanager --help"
echo "  - Launch GUI: vmmanager gui"
echo "  - Create VM: vmmanager create"
echo "  - List VMs: vmmanager list"
echo ""
echo "For more information, see the README.md file."
echo ""
