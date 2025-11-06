#!/bin/bash
# Installation script for PyBluez with Python 3.12+ compatibility fix

echo "Installing PyBluez with Python 3.12+ compatibility fix..."
echo ""

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "Warning: This script is designed for Linux. PyBluez may not work on other platforms."
fi

# Check if system dependencies are installed
echo "Step 1: Checking system dependencies..."
if ! dpkg -l | grep -q libbluetooth-dev; then
    echo "libbluetooth-dev is not installed. Installing system dependencies..."
    echo "NOTE: This requires sudo privileges. Please enter your password when prompted."
    sudo apt-get update
    sudo apt-get install -y libbluetooth-dev python3-dev build-essential
else
    echo "libbluetooth-dev is already installed."
fi

if ! dpkg -l | grep -q python3-dev; then
    echo "python3-dev is not installed. Installing..."
    sudo apt-get install -y python3-dev build-essential
else
    echo "python3-dev is already installed."
fi

# Method 1: Try installing directly from GitHub (PERMANENT FIX - recommended)
echo ""
echo "Step 2: Attempting to install PyBluez from GitHub (has fix already applied)..."
pip install git+https://github.com/pybluez/pybluez.git#egg=pybluez

# Verify installation
python3 -c "import bluetooth; print('PyBluez installed successfully!')" 2>/dev/null
if [ $? -eq 0 ]; then
    echo ""
    echo "✓ PyBluez installation completed successfully from GitHub!"
    echo ""
    echo "You can now run the Bluetooth voice chat program:"
    echo "  python bluetooth_voice_chat.py"
    exit 0
fi

# Method 2: Fallback - manual patch if GitHub install fails
echo ""
echo "GitHub install failed, trying manual patch method..."
echo "Step 3: Cloning PyBluez repository for manual patching..."

if [ -d "pybluez" ]; then
    echo "PyBluez directory already exists. Removing..."
    rm -rf pybluez
fi

git clone https://github.com/pybluez/pybluez.git
cd pybluez

# Patch setup.py to remove use_2to3
echo ""
echo "Step 4: Patching setup.py to fix Python 3.12+ compatibility..."
if [ -f "setup.py" ]; then
    # Remove or comment out use_2to3=True line
    sed -i 's/use_2to3=True/# use_2to3=True  # Removed for Python 3.12+ compatibility/' setup.py
    echo "setup.py patched successfully"
else
    echo "Error: setup.py not found!"
    exit 1
fi

# Install PyBluez
echo ""
echo "Step 5: Installing PyBluez..."
pip install .

# Return to original directory
cd ..

# Verify installation
echo ""
echo "Step 6: Verifying installation..."
python3 -c "import bluetooth; print('PyBluez installed successfully!')" 2>/dev/null
if [ $? -eq 0 ]; then
    echo ""
    echo "✓ PyBluez installation completed successfully!"
    echo ""
    echo "You can now run the Bluetooth voice chat program:"
    echo "  python bluetooth_voice_chat.py"
else
    echo ""
    echo "✗ Installation may have failed. Please check the error messages above."
    exit 1
fi

