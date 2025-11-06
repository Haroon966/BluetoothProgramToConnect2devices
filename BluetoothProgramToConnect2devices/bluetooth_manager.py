"""Bluetooth device discovery and connection management"""

import time
import platform
import socket
from typing import Optional, List, Tuple
import bluetooth_config

# Platform-specific imports
if bluetooth_config.PLATFORM == 'linux':
    try:
        import bluetooth as bt
        BLUETOOTH_AVAILABLE = True
    except ImportError:
        BLUETOOTH_AVAILABLE = False
        print("Warning: PyBluez not installed. Install with: pip install pybluez")
else:
    BLUETOOTH_AVAILABLE = False
    # For Windows, we'll use socket library which has limited Bluetooth support
    bt = None


class BluetoothManager:
    """Manages Bluetooth device discovery and connections"""
    
    def __init__(self):
        """Initialize Bluetooth manager"""
        self.socket = None
        self.server_socket = None
        self.connected_device = None
        self.connected_address = None
        self.is_connected = False
        self.is_server = False
        
        if not BLUETOOTH_AVAILABLE and bluetooth_config.PLATFORM == 'linux':
            raise RuntimeError(
                "Bluetooth not available. Please install PyBluez: pip install pybluez"
            )
    
    def scan_devices(self, duration: int = None) -> List[Tuple[str, str]]:
        """
        Scan for nearby Bluetooth devices
        
        Args:
            duration: Scan duration in seconds (default from config)
            
        Returns:
            List of tuples (name, address) for discovered devices
        """
        if duration is None:
            duration = bluetooth_config.BLUETOOTH_SCAN_DURATION
        
        devices = []
        
        if bluetooth_config.PLATFORM == 'linux' and BLUETOOTH_AVAILABLE:
            try:
                print(f"Scanning for Bluetooth devices for {duration} seconds...")
                nearby_devices = bt.discover_devices(
                    duration=duration,
                    lookup_names=True,
                    flush_cache=True
                )
                
                for addr, name in nearby_devices:
                    # Normalize name for filtering
                    try:
                        name_str = name or ""
                    except Exception:
                        name_str = ""

                    # Apply target name filter if configured
                    if bluetooth_config.TARGET_DEVICE_NAME:
                        target = bluetooth_config.TARGET_DEVICE_NAME
                        if bluetooth_config.TARGET_NAME_STRICT:
                            if name_str.lower() != target.lower():
                                continue
                        else:
                            if target.lower() not in name_str.lower():
                                continue

                    devices.append((name_str, addr))
                    print(f"Found: {name_str} ({addr})")
                
            except Exception as e:
                print(f"Error scanning for devices: {e}")
        else:
            print(f"Bluetooth scanning not fully supported on {bluetooth_config.PLATFORM}")
            print("Please use system Bluetooth settings to pair devices first.")
        
        return devices
    
    def get_paired_devices(self) -> List[Tuple[str, str]]:
        """
        Get list of already paired Bluetooth devices
        
        Returns:
            List of tuples (name, address) for paired devices
        """
        paired = []
        
        if bluetooth_config.PLATFORM == 'linux' and BLUETOOTH_AVAILABLE:
            try:
                # Get paired devices (this requires system Bluetooth service)
                # Note: This is a simplified approach - may need adjustment per system
                nearby_devices = bt.discover_devices(
                    duration=2,
                    lookup_names=True,
                    flush_cache=False
                )
                
                # Filter for devices that are likely paired (in range)
                for addr, name in nearby_devices:
                    try:
                        # Try to get services to check if device is accessible
                        services = bt.find_service(address=addr)
                        if services:
                            # Apply target name filter if configured
                            name_str = (name or "")
                            if bluetooth_config.TARGET_DEVICE_NAME:
                                target = bluetooth_config.TARGET_DEVICE_NAME
                                if bluetooth_config.TARGET_NAME_STRICT:
                                    if name_str.lower() != target.lower():
                                        continue
                                else:
                                    if target.lower() not in name_str.lower():
                                        continue
                            paired.append((name_str, addr))
                    except:
                        pass
                        
            except Exception as e:
                print(f"Error getting paired devices: {e}")
        
        return paired
    
    def start_server(self, port: int = None) -> bool:
        """
        Start listening for incoming Bluetooth connections (server mode)
        
        Args:
            port: RFCOMM port to listen on (default from config)
            
        Returns:
            True if server started successfully, False otherwise
        """
        if port is None:
            port = bluetooth_config.BLUETOOTH_RFCOMM_CHANNEL
        
        if bluetooth_config.PLATFORM == 'linux' and BLUETOOTH_AVAILABLE:
            try:
                # Clean up any existing socket
                if self.server_socket:
                    try:
                        self.server_socket.close()
                    except:
                        pass
                
                self.server_socket = bt.BluetoothSocket(bt.RFCOMM)
                self.server_socket.bind(("", port))
                self.server_socket.listen(1)
                self.is_server = True
                
                print(f"Server mode: Listening for connections on port {port}...")
                print("Waiting for another device to connect...")
                
                # Accept connection
                self.socket, client_info = self.server_socket.accept()
                self.connected_address = client_info[0]
                self.is_connected = True
                
                # Try to get device name
                try:
                    self.connected_device = bt.lookup_name(self.connected_address)
                except:
                    self.connected_device = self.connected_address
                
                print(f"Connected to {self.connected_device} ({self.connected_address})")
                
                # Close server socket, we only need the client socket now
                if self.server_socket:
                    self.server_socket.close()
                    self.server_socket = None
                
                return True
                
            except bt.BluetoothError as e:
                print(f"Bluetooth server error: {e}")
                self.disconnect()
                return False
            except Exception as e:
                print(f"Server error: {e}")
                self.disconnect()
                return False
        else:
            print(f"Bluetooth server not fully supported on {bluetooth_config.PLATFORM}")
            return False
    
    def connect_to_device(self, address: str, port: int = None) -> bool:
        """
        Connect to a Bluetooth device (client mode)
        
        Args:
            address: Bluetooth MAC address
            port: RFCOMM port (default from config)
            
        Returns:
            True if connection successful, False otherwise
        """
        if port is None:
            port = bluetooth_config.BLUETOOTH_RFCOMM_CHANNEL
        
        if bluetooth_config.PLATFORM == 'linux' and BLUETOOTH_AVAILABLE:
            try:
                # Clean up any existing socket
                if self.socket:
                    try:
                        self.socket.close()
                    except:
                        pass
                
                self.socket = bt.BluetoothSocket(bt.RFCOMM)
                self.socket.settimeout(bluetooth_config.BLUETOOTH_CONNECTION_TIMEOUT)
                
                print(f"Client mode: Connecting to {address} on port {port}...")
                self.socket.connect((address, port))
                
                self.connected_address = address
                self.is_connected = True
                self.is_server = False
                
                # Try to get device name
                try:
                    self.connected_device = bt.lookup_name(address)
                except:
                    self.connected_device = address
                
                print(f"Connected to {self.connected_device} ({address})")
                return True
                
            except bt.BluetoothError as e:
                print(f"Bluetooth connection error: {e}")
                self.disconnect()
                return False
            except Exception as e:
                print(f"Connection error: {e}")
                self.disconnect()
                return False
        else:
            print(f"Bluetooth connection not fully supported on {bluetooth_config.PLATFORM}")
            return False
    
    def auto_connect(self, mode: str = 'auto') -> bool:
        """
        Automatically connect - tries both server and client modes
        
        Args:
            mode: 'auto', 'server', or 'client'
                - 'auto': Try client first, fallback to server if connection fails
                - 'server': Start as server (listen for connections)
                - 'client': Try to connect as client
        
        Returns:
            True if connection successful, False otherwise
        """
        if mode == 'server':
            return self.start_server()
        
        print("Starting auto-connect...")
        
        # First try client mode (connect to another device)
        if mode != 'server':
            # First try to get paired devices
            paired = self.get_paired_devices()
            
            if not paired:
                # If no paired devices found, scan for devices
                print("No paired devices found, scanning for nearby devices...")
                paired = self.scan_devices(duration=5)
            
            if paired:
                # Try to connect to first available device
                for name, address in paired:
                    print(f"Attempting to connect to {name} ({address})...")
                    if self.connect_to_device(address):
                        return True
                    time.sleep(bluetooth_config.BLUETOOTH_RETRY_DELAY)
            
            # If client mode failed and mode is 'auto', try server mode
            if mode == 'auto':
                print("Client connection failed, trying server mode...")
                print("Waiting 5 seconds for other device to attempt connection...")
                time.sleep(5)
                return self.start_server()
        
        print("Failed to connect to any device")
        return False
    
    def send_data(self, data: bytes) -> bool:
        """
        Send data over Bluetooth connection
        
        Args:
            data: Bytes to send
            
        Returns:
            True if send successful, False otherwise
        """
        if not self.is_connected or self.socket is None:
            return False
        
        try:
            self.socket.send(data)
            return True
        except Exception as e:
            print(f"Error sending data: {e}")
            self.disconnect()
            return False
    
    def receive_data(self, size: int) -> Optional[bytes]:
        """
        Receive data from Bluetooth connection
        
        Args:
            size: Number of bytes to receive
            
        Returns:
            Received bytes or None if error
        """
        if not self.is_connected or self.socket is None:
            return None
        
        try:
            data = self.socket.recv(size)
            if not data:
                self.disconnect()
                return None
            return data
        except socket.timeout:
            return None
        except Exception as e:
            print(f"Error receiving data: {e}")
            self.disconnect()
            return None
    
    def disconnect(self):
        """Disconnect from Bluetooth device"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None
        
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
            self.server_socket = None
        
        self.is_connected = False
        self.is_server = False
        self.connected_device = None
        self.connected_address = None
        print("Disconnected from Bluetooth device")
    
    def is_device_connected(self) -> bool:
        """Check if device is currently connected"""
        return self.is_connected

