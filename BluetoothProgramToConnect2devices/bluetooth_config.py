"""Configuration settings for Bluetooth Audio Communication"""

# Audio Settings
AUDIO_SAMPLE_RATE = 44100  # Hz
AUDIO_CHUNK_SIZE = 4096  # Bytes per chunk
AUDIO_CHANNELS = 1  # Mono (1) or Stereo (2)
AUDIO_FORMAT_BITS = 16  # 16-bit audio
AUDIO_FORMAT = 'int16'  # PyAudio format

# Bluetooth Settings
BLUETOOTH_RFCOMM_CHANNEL = 1  # RFCOMM channel for connection
BLUETOOTH_SCAN_DURATION = 10  # Seconds to scan for devices
BLUETOOTH_CONNECTION_TIMEOUT = 30  # Seconds to wait for connection
BLUETOOTH_RETRY_DELAY = 2  # Seconds between retry attempts
BLUETOOTH_MAX_RETRIES = 5  # Maximum connection retry attempts

# Connection Settings
AUTO_CONNECT_ENABLED = True  # Auto-connect to first available device
AUTO_RECONNECT_ENABLED = True  # Auto-reconnect on disconnection
RECONNECT_DELAY = 3  # Seconds to wait before reconnecting
CONNECTION_MODE = 'auto'  # 'auto', 'server', or 'client'
# - 'auto': Try client first, fallback to server
# - 'server': Start as server (listen for connections) - recommended for first device
# - 'client': Try to connect as client - recommended for second device

# Audio Buffer Settings
AUDIO_BUFFER_SIZE = 10  # Number of chunks to buffer
AUDIO_SILENCE_THRESHOLD = 500  # Minimum audio level to transmit

# Platform Detection
import platform
PLATFORM = platform.system().lower()  # 'linux', 'windows', 'darwin', etc.

# Bluetooth Service UUID (for SPP profile)
BLUETOOTH_SPP_UUID = "00001101-0000-1000-8000-00805F9B34FB"

# Target Device Filter
# If set, will only attempt to connect to devices whose advertised name matches this (case-insensitive)
TARGET_DEVICE_NAME = "zoro"
TARGET_NAME_STRICT = True  # If True: exact match; If False: substring match

