# Bluetooth Voice Chat Program

A standalone Python program that enables two devices to communicate via Bluetooth audio in full-duplex mode. Both devices run the same program and automatically connect to each other for voice communication.

## Features

- 🔵 **Auto-Connect**: Automatically scans and connects to the first available paired Bluetooth device
- 🎤 **Full-Duplex Communication**: Simultaneous two-way voice communication
- 🔊 **Real-Time Audio**: Low-latency audio streaming using PyAudio
- 🔄 **Auto-Reconnect**: Automatically reconnects if connection is lost
- 🖥️ **Cross-Platform**: Works on Linux, Windows, Raspberry Pi (with platform-specific notes)

## Prerequisites

### System Requirements

- **Python 3.8+**
- **Bluetooth adapter** (built-in or USB)
- **Microphone** (for voice input)
- **Speakers/Headphones** (for audio output)
- **Two devices** with Bluetooth capability

### Platform-Specific Requirements

#### Linux / Raspberry Pi

1. **Install system Bluetooth libraries (REQUIRED before installing PyBluez):**
   ```bash
   sudo apt-get update
   sudo apt-get install bluez bluez-tools python3-dev libbluetooth-dev build-essential
   ```
   **Important:** Without `libbluetooth-dev`, PyBluez installation will fail with `bluetooth/bluetooth.h: No such file or directory`

2. **Install PyAudio dependencies:**
   ```bash
   sudo apt-get install portaudio19-dev
   ```

3. **Ensure Bluetooth service is running:**
   ```bash
   sudo systemctl start bluetooth
   sudo systemctl enable bluetooth
   ```

#### Windows

1. **Install PyAudio:**
   - May require Visual C++ Build Tools
   - Or download pre-built wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio

2. **Bluetooth Support:**
   - Windows Bluetooth support is limited in Python
   - May need to use Windows Bluetooth APIs or alternative libraries
   - Primary implementation is optimized for Linux

#### Android / iPhone

- **Not supported directly** - Requires native mobile app development
- Android: Would need Java/Kotlin app using Android Bluetooth APIs
- iPhone: Would need Swift/Objective-C app using Core Bluetooth framework
- Consider using existing voice chat apps or developing separate native applications

#### Arduino

- **Not supported directly** - Requires hardware-level implementation
- Arduino would need:
  - Bluetooth module (HC-05, HC-06, or BLE module)
  - Custom firmware for audio streaming
  - Separate codebase in C/C++ for Arduino
  - Consider using dedicated audio Bluetooth modules

## Installation

1. **Navigate to the Bluetooth program directory:**
   ```bash
   cd "BluetoothProgramToConnect2devices"
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   
   **Note:** PyBluez installation may fail with Python 3.12+. If you encounter the `use_2to3 is invalid` error, use the installation script:
   ```bash
   chmod +x install_pybluez.sh
   ./install_pybluez.sh
   ```
   
   Or follow the manual installation steps in the Troubleshooting section below.

   If using a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Linux/Mac
   # or
   venv\Scripts\activate  # On Windows
   pip install -r requirements.txt
   ```

3. **Install main project dependencies** (if not already installed):
   ```bash
   cd ..
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

**IMPORTANT:** For two devices to connect, one must act as a server (listener) and the other as a client (connector).

**Method 1: Recommended - Explicit Server/Client Mode**

1. **On both devices**, ensure Bluetooth is enabled and devices are discoverable

2. **Pair the devices** using system Bluetooth settings (if not already paired)

3. **On Device 1 (Server - Start First):**
   - Edit `bluetooth_config.py` and set: `CONNECTION_MODE = 'server'`
   - Run: `python bluetooth_voice_chat.py`
   - Wait for "Server mode: Listening for connections..."

4. **On Device 2 (Client - Start Second):**
   - Edit `bluetooth_config.py` and set: `CONNECTION_MODE = 'client'`
   - Run: `python bluetooth_voice_chat.py`
   - It will connect to Device 1

5. **Once connected:**
   - Both devices will show "CONNECTED - Voice chat is active!"
   - Speak into your microphone - your voice will be transmitted to the other device
   - Full-duplex communication is active

6. **Press Ctrl+C** on either device to disconnect and exit

**Method 2: Auto Mode (Less Reliable)**

1. Set `CONNECTION_MODE = 'auto'` in `bluetooth_config.py` on both devices
2. Start one device first, wait a few seconds, then start the second device
3. The first device will try client mode, fail, then become a server
4. The second device will connect as client

**Note:** Auto mode may require timing coordination between devices.

### Manual Connection (if auto-connect fails)

If auto-connect doesn't work, you can modify the code to:
- List available devices
- Select a specific device to connect to
- Use a specific Bluetooth MAC address

## Configuration

Edit `bluetooth_config.py` to customize settings:

### Audio Settings
- `AUDIO_SAMPLE_RATE`: Audio sample rate (default: 44100 Hz)
- `AUDIO_CHUNK_SIZE`: Audio buffer size (default: 4096 bytes)
- `AUDIO_CHANNELS`: Mono (1) or Stereo (2)
- `AUDIO_SILENCE_THRESHOLD`: Minimum audio level to transmit

### Bluetooth Settings
- `BLUETOOTH_SCAN_DURATION`: How long to scan for devices
- `BLUETOOTH_CONNECTION_TIMEOUT`: Connection timeout
- `AUTO_CONNECT_ENABLED`: Enable/disable auto-connect
- `AUTO_RECONNECT_ENABLED`: Enable/disable auto-reconnect
- `CONNECTION_MODE`: Connection mode - 'auto', 'server', or 'client'
  - `'server'`: Start as listener (recommended for first device)
  - `'client'`: Connect to another device (recommended for second device)
  - `'auto'`: Try client first, fallback to server

## Troubleshooting

### PyBluez Installation Error (use_2to3 invalid)

**Problem:** PyBluez 0.23 has compatibility issues with Python 3.12+ and newer setuptools versions, showing error: `error in PyBluez setup command: use_2to3 is invalid.`

**Solution - Choose one of these methods:**

**Option 1: Install directly from GitHub (PERMANENT FIX - Recommended)**
```bash
# IMPORTANT: Install system dependencies first (required for compilation)
sudo apt-get update
sudo apt-get install libbluetooth-dev python3-dev build-essential

# Install directly from GitHub - the fix is already in the repository
pip install git+https://github.com/pybluez/pybluez.git#egg=pybluez
```
**This is a permanent fix** - the GitHub repository already has the fix applied. This is the best long-term solution.

**Note:** The error `bluetooth/bluetooth.h: No such file or directory` means you need to install `libbluetooth-dev` first. This is a system package, not a Python package.

**Option 2: Use the installation script (automated)**
```bash
chmod +x install_pybluez.sh
./install_pybluez.sh
```
The script tries Option 1 first, then falls back to manual patching if needed.

**Option 3: Manual patch (if GitHub install fails)**
```bash
# Install system dependencies first (REQUIRED)
sudo apt-get update
sudo apt-get install libbluetooth-dev python3-dev build-essential

# Clone and patch PyBluez
git clone https://github.com/pybluez/pybluez.git
cd pybluez

# Remove or comment out the line: use_2to3=True
sed -i 's/use_2to3=True/# use_2to3=True/' setup.py

# Install
pip install .
cd ..
```

**Option 4: Install with --no-build-isolation (temporary workaround)**
```bash
sudo apt-get install libbluetooth-dev python3-dev
pip install pybluez --no-build-isolation
```

**Option 5: Use pybluez2 (Alternative maintained fork)**
```bash
sudo apt-get install libbluetooth-dev python3-dev
pip install pybluez2
```
Note: If using pybluez2, you may need to update the import in `bluetooth_manager.py`:
```python
import bluetooth2 as bt  # instead of import bluetooth as bt
```

**Option 6: Downgrade setuptools (last resort, not recommended)**
```bash
pip install "setuptools<65.0"
pip install pybluez
```

**Windows:**
- PyBluez may not work on Windows
- Consider using alternative Bluetooth libraries or native Windows APIs

### "No Bluetooth devices found"

1. Ensure Bluetooth is enabled on both devices
2. Make sure devices are in pairing mode or already paired
3. Check Bluetooth adapter is working: `bluetoothctl` (Linux)
4. Verify devices are within range (typically 10 meters)

### "Connection failed" Error

1. **Ensure devices are paired** before running the program
2. **Check connection mode** - one device must be server, one must be client
   - Set `CONNECTION_MODE = 'server'` on first device
   - Set `CONNECTION_MODE = 'client'` on second device
   - Start server device FIRST, then start client device
3. **Check firewall settings** (may block Bluetooth connections)
4. **Try running with elevated permissions** (Linux): `sudo python bluetooth_voice_chat.py`
5. **Verify RFCOMM channel** is correct (check `bluetooth_config.py`)
6. **Error `[Errno 77] File descriptor in bad state`** usually means:
   - Both devices are trying to connect (client mode) at the same time
   - Solution: Set one device to server mode and start it first

### Audio Issues

1. **No audio input:**
   - Check microphone permissions
   - Verify microphone is working in system settings
   - Adjust `AUDIO_SILENCE_THRESHOLD` in config

2. **No audio output:**
   - Check speaker/headphone connection
   - Verify system volume settings
   - Test audio playback with other applications

3. **Echo or feedback:**
   - Use headphones instead of speakers
   - Adjust microphone sensitivity
   - Increase distance between mic and speakers

### Connection Drops Frequently

1. Ensure devices are within Bluetooth range (typically 10 meters)
2. Reduce interference (move away from WiFi routers, other Bluetooth devices)
3. Increase `RECONNECT_DELAY` in config
4. Check battery levels on both devices

## Architecture

### Components

1. **`bluetooth_manager.py`**: Handles Bluetooth device discovery and connection
2. **`audio_stream.py`**: Manages audio capture and playback with threading
3. **`bluetooth_voice_chat.py`**: Main application orchestrating components
4. **`bluetooth_config.py`**: Configuration settings

### How It Works

1. **Discovery**: Scans for nearby Bluetooth devices
2. **Connection**: Establishes RFCOMM socket connection
3. **Audio Capture**: Captures audio from microphone in separate thread
4. **Audio Transmission**: Sends audio data over Bluetooth connection
5. **Audio Reception**: Receives audio data in separate thread
6. **Audio Playback**: Plays received audio through speakers

## Limitations

- **Primary Platform**: Optimized for Linux; Windows support is limited
- **Mobile Platforms**: Requires native app development (Android/iOS)
- **Arduino**: Not supported; would need separate hardware implementation
- **Audio Quality**: Dependent on Bluetooth bandwidth and device capabilities
- **Latency**: Some latency may occur due to Bluetooth transmission

## Future Enhancements

- Device selection menu (choose from multiple devices)
- Audio codec support (compression for better quality)
- Connection status indicators
- Audio level meters
- Recording functionality
- Multi-device support (conference mode)

## License

This program is provided as-is for educational and personal use.

## Support

For issues specific to:
- **Linux**: Check BlueZ documentation and system logs
- **Windows**: May require alternative implementation
- **Raspberry Pi**: Follow Linux instructions
- **Mobile/Arduino**: Requires separate native development

## Notes

- This program uses RFCOMM sockets for data transmission, not standard Bluetooth audio profiles (A2DP/HFP)
- Audio quality depends on Bluetooth bandwidth and may vary between devices
- For production use, consider implementing proper audio codecs and error correction
- Ensure compliance with local regulations regarding Bluetooth device usage

