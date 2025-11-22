#!/bin/bash
# Installation script for the jarvis project
# Handles special pyswisseph and flatlib installation requirements

set -e  # Exit on error

echo "=== Jarvis Installation Script ==="
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Check if pyswisseph directory exists
if [ ! -d "pyswisseph" ]; then
    echo ""
    echo "Cloning pyswisseph repository..."
    git clone https://github.com/astrorigin/pyswisseph.git
    cd pyswisseph
    echo "Initializing git submodules..."
    git submodule update --init --recursive
    cd ..
else
    echo "✓ pyswisseph directory already exists"
    # Make sure submodules are initialized
    if [ ! -f "pyswisseph/libswe/swecl.c" ]; then
        echo "Initializing git submodules..."
        cd pyswisseph
        git submodule update --init --recursive
        cd ..
    else
        echo "✓ pyswisseph submodules already initialized"
    fi
fi

# Install pyswisseph
echo ""
echo "Installing pyswisseph (from local clone with Python 3.13 support)..."
pip install -e ./pyswisseph

# Install flatlib without dependencies
echo ""
echo "Installing flatlib (without dependencies - works with newer pyswisseph)..."
pip install --no-deps flatlib

# Install other requirements
echo ""
echo "Installing other requirements..."
pip install fastapi 'uvicorn[standard]' pydantic requests python-dotenv

# Verify installation
echo ""
echo "=== Verifying installation ==="
python -c "
import swisseph as swe
import flatlib
import fastapi
print('✓ pyswisseph version:', swe.version)
print('✓ flatlib imported successfully')
print('✓ fastapi and other packages imported successfully')
"

echo ""
echo "=== Installation complete! ==="
echo ""
echo "To activate the virtual environment:"
echo "  source .venv/bin/activate"
echo ""
