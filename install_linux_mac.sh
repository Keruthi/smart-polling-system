#!/bin/bash
echo "============================================"
echo " Smart Polling System - Installer (Linux/Mac)"
echo "============================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 not found. Install Python 3.9+"
    exit 1
fi

echo "Python found: $(python3 --version)"
echo ""

# Linux specific
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "Installing system dependencies..."
    sudo apt-get update -y
    sudo apt-get install -y cmake libboost-all-dev python3-tk
fi

# Mac specific
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Installing via Homebrew..."
    if command -v brew &> /dev/null; then
        brew install cmake
    fi
fi

echo ""
echo "Installing Python packages..."
pip3 install cmake
pip3 install dlib
pip3 install face-recognition
pip3 install opencv-python
pip3 install Pillow
pip3 install numpy
pip3 install python-docx
pip3 install PyMuPDF

echo ""
echo "============================================"
echo " Installation Complete!"
echo " Run: python3 main.py"
echo "============================================"
