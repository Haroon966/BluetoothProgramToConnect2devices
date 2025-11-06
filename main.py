"""Main application entry point for Voice AI Assistant"""

import sys
from ai_assistant import AIAssistant
from voice_handler import VoiceHandler


def print_banner():
    """Display welcome banner"""
    print("\n" + "="*60)
    print("   Voice AI Assistant - Friendly Companion")
    print("="*60)
    print("Commands:")
    print("  - Type 'voice' or 'v' for voice input mode")
    print("  - Type 'text' or 't' for text input mode")
    print("  - Type 'reset' or 'r' to reset conversation")
    print("  - Type 'quit' or 'q' to exit")
    print("="*60 + "\n")


def voice_mode(assistant: AIAssistant, voice: VoiceHandler):
    """Handle voice input mode"""
    print("\n🎤 Voice Mode Activated")
    print("Say something or say 'back' to return to menu...\n")
    
    while True:
        # Listen for voice input
        user_input = voice.listen()
        
        if not user_input:
            continue
            
        # Check for exit command
        if user_input.lower() in ['back', 'exit', 'quit', 'menu']:
            print("Returning to main menu...\n")
            break
        
        # Get AI response
        print("\nAI is thinking...")
        response = assistant.get_response(user_input)
        
        # Speak the response
        print(f"AI: {response}\n")
        voice.speak(response)
        
        print("Listening again... (or say 'back' to return to menu)")


def text_mode(assistant: AIAssistant, voice: VoiceHandler):
    """Handle text input mode"""
    print("\n📝 Text Mode Activated")
    print("Type your message or 'back' to return to menu...\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Check for exit command
            if user_input.lower() in ['back', 'exit', 'quit', 'menu']:
                print("Returning to main menu...\n")
                break
            
            # Get AI response
            print("\nAI is thinking...")
            response = assistant.get_response(user_input)
            
            # Display and speak the response
            print(f"AI: {response}\n")
            voice.speak(response)
            
        except KeyboardInterrupt:
            print("\nReturning to main menu...\n")
            break
        except EOFError:
            print("\nReturning to main menu...\n")
            break


def main():
    """Main application loop"""
    print_banner()
    
    try:
        # Initialize AI assistant and voice handler
        print("Initializing AI Assistant...")
        assistant = AIAssistant()
        voice = VoiceHandler()
        print("Ready!\n")
        
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("\nPlease create a .env file with your GROQ_API_KEY")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Initialization Error: {e}")
        sys.exit(1)
    
    # Main menu loop
    while True:
        try:
            choice = input("Choose mode (voice/text/reset/quit): ").strip().lower()
            
            if choice in ['voice', 'v']:
                voice_mode(assistant, voice)
            elif choice in ['text', 't']:
                text_mode(assistant, voice)
            elif choice in ['reset', 'r']:
                assistant.reset_conversation()
                print("Conversation reset! Starting fresh.\n")
            elif choice in ['quit', 'q', 'exit']:
                print("\nGoodbye! Have a great day! 👋\n")
                break
            else:
                print("Invalid choice. Please enter 'voice', 'text', 'reset', or 'quit'.\n")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye! Have a great day! 👋\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    main()

