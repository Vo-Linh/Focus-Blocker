#!/bin/bash

# Focus Blocker Launcher Script

echo "========================================"
echo "       Focus Blocker Launcher"
echo "========================================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed."
    echo "Please install Python 3 from https://www.python.org/"
    exit 1
fi

# Check if dependencies are installed
if ! python3 -c "import PyQt5" 2>/dev/null; then
    echo "Installing dependencies..."
    pip3 install -r requirements.txt
    echo ""
fi

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "This application requires sudo privileges to modify the hosts file."
    echo "You will be prompted for your password."
    echo ""
    sudo python3 main.py
else
    python3 main.py
fi
