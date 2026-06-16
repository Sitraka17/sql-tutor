#!/bin/bash

# Setup script for SQL Tutor
# Installs all dependencies and prepares the project for both web and TUI versions

set -e  # Exit on error

echo "📚 SQL Tutor — Setup Script"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check Python version
echo "✓ Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "  Python $python_version"

# Check Node version
echo "✓ Checking Node.js version..."
if command -v node &> /dev/null; then
    node_version=$(node --version)
    echo "  Node $node_version"
else
    echo "  ⚠️  Node.js not found. Frontend will not work without it."
    echo "     Install from: https://nodejs.org"
fi

echo ""
echo "📦 Installing Python dependencies..."

# Install TUI version
echo "  • Installing TUI dependencies..."
pip install -e . --quiet

# Install web backend dependencies
echo "  • Installing FastAPI backend..."
pip install fastapi uvicorn python-multipart pydantic --quiet

echo ""
echo "📦 Installing Frontend dependencies..."

# Install frontend dependencies
if command -v npm &> /dev/null; then
    echo "  • Running npm install..."
    cd frontend
    npm install --silent 2>/dev/null || npm install
    cd ..
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 Ready to use SQL Tutor!"
echo ""
echo "Choose one:"
echo ""
echo "  🖥️  Web Version (Modern UI):"
echo "     chmod +x start-web.sh && ./start-web.sh"
echo "     Then open http://localhost:3000"
echo ""
echo "  🖲️  Terminal Version (TUI):"
echo "     python -m sql_tutor"
echo ""
echo "📖 For more info, see README.md"
echo ""
