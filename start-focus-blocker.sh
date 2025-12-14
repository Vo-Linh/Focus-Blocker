#!/bin/bash

# Focus Blocker Background Launcher

# Check if already running
if pgrep -f "python3.*main.py" > /dev/null; then
    echo "Focus Blocker is already running!"
    exit 0
fi

# Start in background
echo "Starting Focus Blocker in the background..."

# Get the script directory
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Launch in background with nohup
nohup sudo python3 "$DIR/main.py" > /tmp/focus-blocker.log 2>&1 &

# Wait a moment to check if it started
sleep 2

if pgrep -f "python3.*main.py" > /dev/null; then
    echo "✓ Focus Blocker started successfully!"
    echo "  Look for the 🎯 icon in your menubar"
    echo ""
    echo "To view logs: tail -f /tmp/focus-blocker.log"
    echo "To stop: pkill -f 'python3.*main.py'"
else
    echo "✗ Failed to start Focus Blocker"
    echo "Check logs: cat /tmp/focus-blocker.log"
fi
