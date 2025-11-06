"""Audio stream handling for full-duplex Bluetooth communication"""

import pyaudio
import threading
import queue
import time
from typing import Optional, Callable
import bluetooth_config


class AudioStream:
    """Handles audio capture and playback for full-duplex communication"""
    
    def __init__(self, send_callback: Callable[[bytes], None]):
        """
        Initialize audio stream
        
        Args:
            send_callback: Function to call with audio data to send
        """
        self.send_callback = send_callback
        self.audio = pyaudio.PyAudio()
        
        # Audio format settings
        self.sample_rate = bluetooth_config.AUDIO_SAMPLE_RATE
        self.chunk_size = bluetooth_config.AUDIO_CHUNK_SIZE
        self.channels = bluetooth_config.AUDIO_CHANNELS
        self.format_size = bluetooth_config.AUDIO_FORMAT_BITS // 8
        
        # PyAudio format
        if bluetooth_config.AUDIO_FORMAT_BITS == 16:
            self.format = pyaudio.paInt16
        else:
            self.format = pyaudio.paInt16
        
        # Audio streams
        self.input_stream = None
        self.output_stream = None
        
        # Threading
        self.capture_thread = None
        self.playback_thread = None
        self.running = False
        
        # Audio buffer queue
        self.audio_queue = queue.Queue(maxsize=bluetooth_config.AUDIO_BUFFER_SIZE)
        
        # Initialize audio streams
        self._setup_audio_streams()
    
    def _setup_audio_streams(self):
        """Setup input and output audio streams"""
        try:
            # Input stream (microphone)
            self.input_stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=None
            )
            
            # Output stream (speakers)
            self.output_stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                output=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=None
            )
            
            print("Audio streams initialized successfully")
            
        except Exception as e:
            print(f"Error setting up audio streams: {e}")
            raise
    
    def _capture_audio(self):
        """Capture audio from microphone and send via callback"""
        print("Audio capture started")
        
        while self.running:
            try:
                # Read audio data from microphone
                audio_data = self.input_stream.read(
                    self.chunk_size,
                    exception_on_overflow=False
                )
                
                # Check if audio level is above threshold (avoid sending silence)
                audio_level = self._calculate_audio_level(audio_data)
                
                if audio_level > bluetooth_config.AUDIO_SILENCE_THRESHOLD:
                    # Send audio data via callback
                    if self.send_callback:
                        self.send_callback(audio_data)
                
            except Exception as e:
                if self.running:
                    print(f"Error capturing audio: {e}")
                break
    
    def _playback_audio(self):
        """Play received audio data"""
        print("Audio playback started")
        
        while self.running:
            try:
                # Get audio data from queue (with timeout)
                try:
                    audio_data = self.audio_queue.get(timeout=0.1)
                    
                    # Play audio
                    if self.output_stream and audio_data:
                        self.output_stream.write(audio_data)
                    
                except queue.Empty:
                    continue
                
            except Exception as e:
                if self.running:
                    print(f"Error playing audio: {e}")
                break
    
    def _calculate_audio_level(self, audio_data: bytes) -> int:
        """
        Calculate audio level from audio data
        
        Args:
            audio_data: Raw audio bytes
            
        Returns:
            Audio level (0-65535 for 16-bit)
        """
        import struct
        
        if bluetooth_config.AUDIO_FORMAT_BITS == 16:
            # Convert bytes to 16-bit integers
            samples = struct.unpack(f'<{len(audio_data) // 2}h', audio_data)
            # Calculate RMS (root mean square)
            if samples:
                rms = sum(s * s for s in samples) / len(samples)
                return int(rms ** 0.5)
        return 0
    
    def start(self):
        """Start audio capture and playback threads"""
        if self.running:
            return
        
        self.running = True
        
        # Start capture thread
        self.capture_thread = threading.Thread(
            target=self._capture_audio,
            daemon=True
        )
        self.capture_thread.start()
        
        # Start playback thread
        self.playback_thread = threading.Thread(
            target=self._playback_audio,
            daemon=True
        )
        self.playback_thread.start()
        
        print("Audio streaming started (full-duplex mode)")
    
    def stop(self):
        """Stop audio capture and playback"""
        if not self.running:
            return
        
        self.running = False
        
        # Wait for threads to finish
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
        if self.playback_thread:
            self.playback_thread.join(timeout=2)
        
        # Stop streams
        if self.input_stream:
            self.input_stream.stop_stream()
            self.input_stream.close()
        if self.output_stream:
            self.output_stream.stop_stream()
            self.output_stream.close()
        
        print("Audio streaming stopped")
    
    def receive_audio(self, audio_data: bytes):
        """
        Receive audio data to play back
        
        Args:
            audio_data: Audio bytes to play
        """
        if not self.running:
            return
        
        try:
            # Add to queue (non-blocking, drop if full)
            if not self.audio_queue.full():
                self.audio_queue.put(audio_data, block=False)
        except queue.Full:
            # Drop oldest audio if queue is full
            try:
                self.audio_queue.get_nowait()
                self.audio_queue.put(audio_data, block=False)
            except:
                pass
    
    def cleanup(self):
        """Clean up audio resources"""
        self.stop()
        if self.audio:
            self.audio.terminate()

