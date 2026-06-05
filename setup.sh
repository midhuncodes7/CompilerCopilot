#!/bin/bash

# Compiler Copilot Setup Script
set -e

echo "🚀 Setting up Compiler Copilot..."

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.9"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python 3.9+ required. Found: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python version: $PYTHON_VERSION"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating directory structure..."
mkdir -p src/{mcp,debugger,compiler,llm,shell}
mkdir -p config
mkdir -p examples
mkdir -p tests
mkdir -p logs

# Create config file if it doesn't exist
if [ ! -f "config/.env" ]; then
    echo "📝 Creating configuration file..."
    cp config/env.example config/.env
    echo "⚠️  Please edit config/.env with your settings"
fi

# Make scripts executable
chmod +x compiler-copilot.sh
chmod +x src/shell/interactive.py

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit config/.env with your settings"
echo "2. Run: source venv/bin/activate"
echo "3. Run: ./compiler-copilot.sh"

# Made with Bob
