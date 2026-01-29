#!/bin/bash

# Furnish Fusion Server Startup Script
# This script sets up AWS credentials and starts the Flask server

cd "/mnt/686AF7164ACBBE24/Fusion Furniture/furnish_fusion"

# Load environment variables from .env file
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Kill any existing server process
echo "Stopping any existing server..."
pkill -f "python3 app.py" 2>/dev/null
sleep 2

# Start the server
echo "Starting Furnish Fusion server..."
nohup python3 app.py > server.log 2>&1 &

# Wait for server to start
sleep 5

# Check if server is running
if pgrep -f "python3 app.py" > /dev/null; then
    echo "✅ Server started successfully!"
    echo "   - Local: http://127.0.0.1:5001"
    echo "   - Network: http://192.168.29.198:5001"
    echo ""
    echo "Server logs: tail -f server.log"
else
    echo "❌ Server failed to start. Check server.log for errors."
    tail -20 server.log
fi
