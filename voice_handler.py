"""Voice input/output handling"""

import speech_recognition as sr
from gtts import gTTS
import pygame
import io
import tempfile
import os
import config


class VoiceHandler:
    """Handles voice input and output"""
    
    def __init__(self):
        """Initialize voice handler with microphone and audio system"""
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = config.AUDIO_ENERGY_THRESHOLD
        self.recognizer.dynamic_energy_threshold = config.AUDIO_DYNAMIC_ENERGY_THRESHOLD
        
        # Initialize pygame mixer for audio playback
        pygame.mixer.init()
        
        # Check microphone availability
        try:
            mic_list = sr.Microphone.list_microphone_names()
            if not mic_list:
                print("Warning: No microphones found. Voice input may not work.")
        except Exception as e:
            print(f"Warning: Could not check microphones: {e}")
    
    def listen(self) -> str:
        """
        Listen to microphone input and convert to text
        
        Returns:
            Recognized text from microphone, or empty string if error
        """
        try:
            with sr.Microphone() as source:
                # Adjust for ambient noise
                print("Adjusting for ambient noise... Please wait.")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening... Speak now!")
                
                # Listen to microphone
                audio = self.recognizer.listen(
                    source, 
                    timeout=config.INPUT_TIMEOUT,
                    phrase_time_limit=config.PHRASE_TIME_LIMIT
                )
                
            try:
                # Use Google's free speech recognition
                text = self.recognizer.recognize_google(audio)
                print(f"You said: {text}")
                return text
                
            except sr.UnknownValueError:
                print("Sorry, I couldn't understand what you said.")
                return ""
                
            except sr.RequestError as e:
                print(f"Error with speech recognition service: {e}")
                return ""
                
        except sr.WaitTimeoutError:
            print("Listening timeout. No speech detected.")
            return ""
            
        except Exception as e:
            print(f"Error during listening: {e}")
            return ""
    
    def speak(self, text: str):
        """
        Convert text to speech and play audio
        
        Args:
            text: Text to convert to speech
        """
        if not text:
            return
            
        try:
            # Create gTTS object
            tts = gTTS(text=text, lang=config.LANGUAGE, slow=config.SLOW)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tmp_file_path = tmp_file.name
                tts.save(tmp_file_path)
            
            # Play audio using pygame
            pygame.mixer.music.load(tmp_file_path)
            pygame.mixer.music.play()
            
            # Wait for playback to finish
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            
            # Clean up temporary file
            try:
                os.unlink(tmp_file_path)
            except Exception:
                pass
                
        except Exception as e:
            print(f"Error during speech synthesis: {e}")
            print(f"Response text: {text}")

