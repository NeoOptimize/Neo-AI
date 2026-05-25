#!/bin/bash
# Startup script for NEO CORE Premium Neo GUI
echo "🚀 Starting NEO CORE Neo Protocol..."
cd ~/neo-ai
# Ensure requirements are met
pip install -r requirements_v2.txt --quiet
# Run the GUI
python3 neo_neo_gui.py
