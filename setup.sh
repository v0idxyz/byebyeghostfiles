#!/bin/bash

# Setup script for PNG Generator with Auto-Upload

echo "Setting up PNG Generator with Auto-Upload..."

# Check for Python and pip
if ! command -v python3 &> /dev/null; then
    echo "Python3 not found. Please install Python 3.7+ first."
    exit 1
fi

# Try different pip commands
PIP_CMD=""
if command -v pip3 &> /dev/null; then
    PIP_CMD="pip3"
elif command -v pip &> /dev/null; then
    PIP_CMD="pip"
elif python3 -m pip --version &> /dev/null; then
    PIP_CMD="python3 -m pip"
else
    echo "pip not found. Please install pip first."
    exit 1
fi

# Install Python dependencies
echo "Installing Python dependencies using: $PIP_CMD"
if [ -f "requirements.txt" ]; then
    echo "Installing from requirements.txt..."
    $PIP_CMD install -r requirements.txt
else
    echo "Installing selenium and webdriver-manager directly..."
    $PIP_CMD install selenium webdriver-manager
fi

# Check if Chrome is installed (macOS specific paths)
CHROME_FOUND=false
if command -v google-chrome &> /dev/null; then
    CHROME_FOUND=true
elif command -v chromium-browser &> /dev/null; then
    CHROME_FOUND=true
elif [ -d "/Applications/Google Chrome.app" ]; then
    CHROME_FOUND=true
elif [ -d "/Applications/Chromium.app" ]; then
    CHROME_FOUND=true
fi

if [ "$CHROME_FOUND" = false ]; then
    echo "Chrome/Chromium not found. Please install Chrome or Chromium browser."
    echo "On macOS: brew install --cask google-chrome"
    echo "On Ubuntu: sudo apt-get install google-chrome-stable"
    echo "Or download from: https://www.google.com/chrome/"
    exit 1
fi

echo "Setup complete!"
echo ""
echo "To run the script:"
echo "python png_generator.py"
echo ""
echo "Note: The script will automatically download and manage ChromeDriver."
