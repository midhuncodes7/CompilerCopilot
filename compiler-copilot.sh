#!/bin/bash

# Compiler Copilot Entry Point
set -e

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Check if virtual environment exists
if [ ! -d "$SCRIPT_DIR/venv" ]; then
    echo "❌ Virtual environment not found. Please run ./setup.sh first."
    exit 1
fi

# Activate virtual environment
source "$SCRIPT_DIR/venv/bin/activate"

# Check if config exists
if [ ! -f "$SCRIPT_DIR/config/.env" ]; then
    echo "❌ Configuration file not found. Please copy config/env.example to config/.env and configure it."
    exit 1
fi

# Export the script directory for use in Python
export COPILOT_ROOT="$SCRIPT_DIR"

# Run the enhanced interactive shell with IBM BOB
python3 "$SCRIPT_DIR/src/shell/interactive_v2.py" "$@"

# Made with Bob
