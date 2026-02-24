#!/bin/bash
# Quick Start Script for EYWA Bot (Linux/Mac)

echo "=================================="
echo "EYWA Bot - Quick Start Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Error: Python 3.11+ required. Current version: $python_version"
    exit 1
fi

echo "✅ Python version OK: $python_version"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "=================================="
echo "✅ Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Copy .env.example to .env"
echo "   cp .env.example .env"
echo ""
echo "2. Edit .env with your credentials"
echo "   nano .env"
echo ""
echo "3. Run the bot"
echo "   python main.py"
echo ""
echo "For Windows users, use setup_windows.bat"
echo ""
