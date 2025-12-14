#!/bin/bash

# Focus Blocker Stopper

echo "Stopping Focus Blocker..."

if pgrep -f "python3.*main.py" > /dev/null; then
    sudo pkill -f "python3.*main.py"
    sleep 1

    if pgrep -f "python3.*main.py" > /dev/null; then
        echo "✗ Failed to stop. Trying force kill..."
        sudo pkill -9 -f "python3.*main.py"
    else
        echo "✓ Focus Blocker stopped successfully"
    fi
else
    echo "Focus Blocker is not running"
fi
