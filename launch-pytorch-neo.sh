#!/bin/bash
# Launcher script for N.E.O. Local PyTorch AI Framework
# Running completely offline on CPU | No Ollama Required

export HF_HUB_ENABLE_HF_TRANSFER=1
export PYTHONWARNINGS="ignore"

# Define Environment & Script Paths
ENV_DIR="/home/zenthralix/neo-ai/venv"
SCRIPT_PATH="/home/zenthralix/neo-ai/pytorch_neo.py"

# Activate Virtual Environment
if [ -d "$ENV_DIR" ]; then
    source "$ENV_DIR/bin/activate"
else
    echo "Error: Virtual environment not found at $ENV_DIR"
    exit 1
fi

# Run the PyTorch Assistant
python3 "$SCRIPT_PATH" "$@"
