#!/bin/bash
# Deploy ByteHunter for zenthralix-lab
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BYTEHUNTER_DIR="/media/zenthralix/zenthralix-lab/bytehunter"
cd "$BYTEHUNTER_DIR"

if [ ! -f "setup-bytehunter.sh" ]; then
    echo "ERROR: setup-bytehunter.sh not found in $BYTEHUNTER_DIR"
    exit 1
fi

bash setup-bytehunter.sh "$@"
