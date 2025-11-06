# Voice AI Assistant with Groq

A friendly AI assistant that listens to your voice or text input and responds with a warm, conversational voice. Built with Groq API for fast, free AI responses.

## Features

- 🎤 **Voice Input**: Speak naturally to the assistant
- 📝 **Text Input**: Type messages as an alternative
- 🔊 **Voice Output**: AI responds with natural-sounding speech
- 💬 **Conversation History**: Maintains context throughout the conversation
- 🤝 **Friendly Personality**: Warm, gentle, and conversational responses
- ⚙️ **Customizable**: Easy to modify personality and settings

## Prerequisites

- Python 3.8 or higher
- Microphone (for voice input)
- Speakers/Headphones (for voice output)
- Groq API key (free at [console.groq.com](https://console.groq.com/))

## Installation

1. **Install system dependencies (Linux only - REQUIRED)**
   
   PyAudio requires system libraries. Install them first:
   ```bash
   sudo apt-get update
   sudo apt-get install portaudio19-dev
   ```
   
   If you don't have sudo access, ask your system administrator or install in a different environment.

2. **Navigate to the project directory**
   ```bash
   cd "/media/windows/Users/Hp/Desktop/New Ai"
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   If you're using a virtual environment (recommended), activate it first:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Linux/Mac
   pip install -r requirements.txt
   ```

4. **Set up your API key**
   
   Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your Groq API key:
   ```
   GROQ_API_KEY=your_actual_api_key_here
   ```

   Get your API key from [Groq Console](https://console.groq.com/)

## Usage

Run the assistant:
```bash
python main.py
```

### Commands

- **`voice` or `v`**: Enter voice input mode (speak to the assistant)
- **`text` or `t`**: Enter text input mode (type messages)
- **`reset` or `r`**: Reset conversation history
- **`quit` or `q`**: Exit the application

### Voice Mode

1. Select `voice` or `v` from the main menu
2. Wait for "Listening..." prompt
3. Speak your message clearly
4. The AI will process and respond with voice
5. Say "back" to return to the main menu

### Text Mode

1. Select `text` or `t` from the main menu
2. Type your message and press Enter
3. The AI will process and respond with voice
4. Type "back" to return to the main menu

## Configuration

Edit `config.py` to customize:

- **Personality**: Modify `PERSONALITY_PROMPT` to change the assistant's personality
- **Model**: Change `GROQ_MODEL` to use a different Groq model
- **Voice Settings**: Adjust language, speed, and timeout settings
- **Audio Settings**: Tune microphone sensitivity

## Changing Personality

To change the AI's personality in the future:

1. Edit the `PERSONALITY_PROMPT` in `config.py`
2. Or use the `update_personality()` method in `ai_assistant.py`

Example:
```python
assistant.update_personality("You are a professional business assistant...")
```

## Troubleshooting

### Microphone not working
- Check microphone permissions
- Ensure microphone is connected and working
- Try adjusting `AUDIO_ENERGY_THRESHOLD` in `config.py`

### Audio playback issues
- Ensure speakers/headphones are connected
- Check system volume settings
- Install required audio libraries

### API errors
- Verify your Groq API key is correct in `.env`
- Check your internet connection
- Ensure you haven't exceeded API rate limits

### Installation issues
- On Linux: Install `portaudio19-dev` for PyAudio
- On Windows: PyAudio may require Visual C++ Build Tools
- Use a virtual environment: `python -m venv venv && source venv/bin/activate`

## Dependencies

- `groq` - Groq API client
- `speech-recognition` - Speech-to-text conversion
- `gtts` - Google Text-to-Speech
- `pygame` - Audio playback
- `python-dotenv` - Environment variable management
- `pyaudio` - Microphone access

## Future Enhancements

- Different personality modes
- Multiple language support
- Conversation save/load
- Custom wake words
- Background listening mode

## License

This project is free to use and modify.

## Support

For issues or questions, check the troubleshooting section or modify the code as needed.

