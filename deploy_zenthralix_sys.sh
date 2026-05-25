#!/bin/bash
# Deploy Neo AI for zenthralix-sys (Linux Mint)
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -f "setup-desktop.sh" ]; then
    echo "ERROR: setup-desktop.sh not found in $SCRIPT_DIR"
    exit 1
fi

bash setup-desktop.sh
