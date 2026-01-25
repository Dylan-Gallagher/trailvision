#!/bin/bash

echo "🚀 Installing MTB Trail Timing..."

# Install Python dependencies
echo "📦 Installing Python packages..."
pip install -r requirements.txt

# Install the CLI tool
echo "🔧 Installing CLI tool..."
pip install -e .

echo "✅ Installation complete!"
echo ""
echo "Usage:"
echo "  mtb-time process <video.mp4>     Process a video file"
echo "  mtb-time list-runs [--trail NAME] List all runs or filter by trail"
echo "  mtb-time list-trails              List all unique trails"
echo "  mtb-time export-trails [-f json|csv] Export data"
echo ""
echo "Run 'mtb-time --help' for more information."