"""Main application for Bluetooth voice chat"""

import sys
import time
import signal
import threading
from bluetooth_manager import BluetoothManager
from audio_stream import AudioStream
import bluetooth_config


class BluetoothVoiceChat:
    """Main application class for Bluetooth voice communication"""
    
    def __init__(self):
        """Initialize the voice chat application"""
        self.bluetooth = None
        self.audio_stream = None
        self.running = False
        self.receive_thread = None
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        if hasattr(signal, 'SIGTERM'):
            signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print("\nShutting down...")
        self.stop()
        sys.exit(0)
    
    def _send_audio(self, audio_data: bytes):
        """
        Send audio data via Bluetooth
        
        Args:
            audio_data: Audio bytes to send
        """
        if self.bluetooth and self.bluetooth.is_device_connected():
            self.bluetooth.send_data(audio_data)
    
    def _receive_audio_loop(self):
        """Loop to receive audio data from Bluetooth"""
        print("Audio receive loop started")
        
        while self.running:
            if not self.bluetooth or not self.bluetooth.is_device_connected():
                time.sleep(0.1)
                continue
            
            try:
                # Receive audio data
                audio_data = self.bluetooth.receive_data(bluetooth_config.AUDIO_CHUNK_SIZE)
                
                if audio_data:
                    # Play received audio
                    if self.audio_stream:
                        self.audio_stream.receive_audio(audio_data)
                else:
                    # Connection lost
                    if bluetooth_config.AUTO_RECONNECT_ENABLED:
                        print("Connection lost, attempting to reconnect...")
                        self._reconnect()
                    else:
                        print("Connection lost")
                        break
                        
            except Exception as e:
                if self.running:
                    print(f"Error in receive loop: {e}")
                break
    
    def _reconnect(self):
        """Attempt to reconnect to Bluetooth device"""
        if not bluetooth_config.AUTO_RECONNECT_ENABLED:
            return
        
        max_attempts = 3
        for attempt in range(max_attempts):
            print(f"Reconnection attempt {attempt + 1}/{max_attempts}...")
            time.sleep(bluetooth_config.RECONNECT_DELAY)
            
            if self.bluetooth.auto_connect():
                print("Reconnected successfully!")
                return
        
        print("Failed to reconnect. Please restart the application.")
        self.stop()
    
    def start(self):
        """Start the voice chat application"""
        print("=" * 60)
        print("   Bluetooth Voice Chat - Full-Duplex Communication")
        print("=" * 60)
        print()
        
        try:
            # Initialize Bluetooth manager
            print("Initializing Bluetooth...")
            self.bluetooth = BluetoothManager()
            
            # Connect to device
            print("Connecting to Bluetooth device...")
            print()
            print("IMPORTANT: For two devices to connect:")
            print("  1. One device should start FIRST (will act as server/listener)")
            print("  2. Second device starts LATER (will connect as client)")
            print("  3. Or use 'auto' mode which tries both (may need timing)")
            if getattr(bluetooth_config, 'TARGET_DEVICE_NAME', None):
                print(f"  Target device name filter is enabled: '{bluetooth_config.TARGET_DEVICE_NAME}'")
            print()
            
            if bluetooth_config.AUTO_CONNECT_ENABLED:
                connection_mode = bluetooth_config.CONNECTION_MODE
                print(f"Attempting auto-connect (mode: {connection_mode})...")
                if connection_mode == 'server':
                    print("Server mode: Waiting for another device to connect...")
                elif connection_mode == 'client':
                    print("Client mode: Attempting to connect to another device...")
                else:
                    print("Auto mode: Will try client first, then server if needed...")
                
                if not self.bluetooth.auto_connect(mode=connection_mode):
                    print()
                    print("Auto-connect failed. Trying server mode...")
                    print("Please start the other device now, or restart this device as server.")
                    if not self.bluetooth.start_server():
                        print("Failed to connect. Please ensure:")
                        print("  - Devices are paired in system Bluetooth settings")
                        print("  - Other device is running the same program")
                        print("  - Bluetooth is enabled on both devices")
                        return
            else:
                # Manual connection (could be extended for device selection)
                devices = self.bluetooth.scan_devices()
                if not devices:
                    print("No devices found")
                    return
                
                # Connect to first device (or could prompt user)
                name, address = devices[0]
                if not self.bluetooth.connect_to_device(address):
                    print("Failed to connect")
                    return
            
            # Initialize audio stream
            print("Initializing audio...")
            self.audio_stream = AudioStream(send_callback=self._send_audio)
            
            # Start audio streaming
            self.audio_stream.start()
            
            # Start receive thread
            self.running = True
            self.receive_thread = threading.Thread(
                target=self._receive_audio_loop,
                daemon=True
            )
            self.receive_thread.start()
            
            print()
            print("=" * 60)
            print("   CONNECTED - Voice chat is active!")
            print("=" * 60)
            print("Speak into your microphone to communicate.")
            print("Press Ctrl+C to disconnect and exit.")
            print("=" * 60)
            print()
            
            # Keep main thread alive
            try:
                while self.running:
                    # Check connection status
                    if not self.bluetooth.is_device_connected():
                        if bluetooth_config.AUTO_RECONNECT_ENABLED:
                            self._reconnect()
                        else:
                            break
                    
                    time.sleep(1)
                    
            except KeyboardInterrupt:
                pass
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.stop()
    
    def stop(self):
        """Stop the voice chat application"""
        if not self.running:
            return
        
        print("\nStopping voice chat...")
        self.running = False
        
        # Stop audio streaming
        if self.audio_stream:
            self.audio_stream.stop()
            self.audio_stream.cleanup()
        
        # Disconnect Bluetooth
        if self.bluetooth:
            self.bluetooth.disconnect()
        
        # Wait for receive thread
        if self.receive_thread:
            self.receive_thread.join(timeout=2)
        
        print("Voice chat stopped. Goodbye!")


def main():
    """Main entry point"""
    app = BluetoothVoiceChat()
    app.start()


if __name__ == "__main__":
    main()

