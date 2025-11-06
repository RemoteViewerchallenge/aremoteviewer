#!/bin/bash

# Remote Viewer Game - Data Collection Setup Script
# This script sets up the data collection environment and runs initial data gathering

echo "Setting up Remote Viewer Game Data Collection Environment..."

# Create necessary directories
mkdir -p images
mkdir -p data_exports
mkdir -p logs

# Install required Python packages
echo "Installing Python dependencies..."
pip3 install requests pillow sqlite3

# Set up database
echo "Initializing database..."
python3 wikimedia_collector.py --init-only

# Run Wikimedia data collection
echo "Starting Wikimedia Commons data collection..."
python3 wikimedia_collector.py > logs/wikimedia_collection.log 2>&1 &
WIKIMEDIA_PID=$!

echo "Wikimedia collection started (PID: $WIKIMEDIA_PID)"
echo "Check logs/wikimedia_collection.log for progress"

# Wait for initial collection to complete
echo "Waiting for initial data collection to complete..."
wait $WIKIMEDIA_PID

# Generate initial database report
echo "Generating database quality report..."
python3 database_manager.py > logs/database_report.log 2>&1

# Export data for Unity
echo "Exporting data for Unity integration..."
python3 -c "
from database_manager import TargetDatabaseManager
manager = TargetDatabaseManager()
manager.export_targets_for_unity('data_exports/unity_targets.json', limit=500)
manager.create_career_mode_datasets()
"

echo "Data collection setup complete!"
echo ""
echo "Files created:"
echo "  - remote_viewer_targets.db (SQLite database)"
echo "  - data_exports/unity_targets.json (Unity integration file)"
echo "  - data_exports/*_targets.json (Career mode datasets)"
echo "  - images/ (Downloaded target photos)"
echo "  - logs/ (Collection and processing logs)"
echo ""
echo "Next steps:"
echo "1. Copy unity_targets.json to your Unity project's StreamingAssets folder"
echo "2. Copy career mode JSON files to Unity project"
echo "3. Update Unity scripts to load target data from JSON files"
echo "4. Test the integration in Unity"

