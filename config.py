"""Configuration settings for the Voice AI Assistant"""

# Personality settings
PERSONALITY_PROMPT = """You are a friendly, gentle, and warm AI assistant. 
You speak like a kind friend who is genuinely interested in the conversation. 
Keep your responses natural, conversational, and not overly formal. 
Be empathetic, supportive, and use a friendly tone. 
Keep responses concise but engaging."""

# Groq API Configuration
GROQ_MODEL = "llama-3.1-8b-instant"  # Fast and free model from Groq
# Alternative models: "llama-3.3-70b-versatile", "mixtral-8x7b-32768"
MAX_TOKENS = 512
TEMPERATURE = 0.7

# Voice Settings
LANGUAGE = "en"  # Language code for TTS
SLOW = False  # TTS speed (False = normal speed)
INPUT_TIMEOUT = 5  # Seconds to wait for voice input
PHRASE_TIME_LIMIT = 10  # Maximum length of voice input in seconds

# Audio Settings
AUDIO_ENERGY_THRESHOLD = 300  # Microphone sensitivity
AUDIO_DYNAMIC_ENERGY_THRESHOLD = True  # Auto-adjust sensitivity

