#!/usr/bin/env bash
cd "$(dirname "$0")/neo_ai_source" || exit 1
if [[ ! -d "venv" ]]; then
  echo "Virtual environment not found. Please run ./install.sh in neo_ai_source first."
  exit 1
fi
source venv/bin/activate
python main.py --classic
