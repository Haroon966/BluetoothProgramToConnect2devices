"""Core AI assistant logic using Groq API"""

import os
from typing import List, Dict
from groq import Groq
from dotenv import load_dotenv
import config

load_dotenv()


class AIAssistant:
    """Handles conversation with Groq API"""
    
    def __init__(self):
        """Initialize the AI assistant with Groq API"""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY not found in environment variables. "
                "Please create a .env file with your Groq API key."
            )
        
        self.client = Groq(api_key=api_key)
        self.model = config.GROQ_MODEL
        self.conversation_history: List[Dict[str, str]] = [
            {"role": "system", "content": config.PERSONALITY_PROMPT}
        ]
        
    def get_response(self, user_input: str) -> str:
        """
        Get AI response for user input
        
        Args:
            user_input: The user's message
            
        Returns:
            AI's response text
        """
        # Add user message to conversation history
        self.conversation_history.append({"role": "user", "content": user_input})
        
        try:
            # Get response from Groq API
            chat_completion = self.client.chat.completions.create(
                messages=self.conversation_history,
                model=self.model,
                max_tokens=config.MAX_TOKENS,
                temperature=config.TEMPERATURE,
            )
            
            # Extract response
            ai_response = chat_completion.choices[0].message.content
            self.conversation_history.append({"role": "assistant", "content": ai_response})
            
            return ai_response
            
        except Exception as e:
            error_msg = f"I apologize, but I encountered an error: {str(e)}"
            return error_msg
    
    def reset_conversation(self):
        """Reset conversation history while keeping personality"""
        self.conversation_history = [
            {"role": "system", "content": config.PERSONALITY_PROMPT}
        ]
    
    def update_personality(self, new_prompt: str):
        """
        Update the personality prompt
        
        Args:
            new_prompt: New personality description
        """
        # Update config
        config.PERSONALITY_PROMPT = new_prompt
        # Reset conversation with new personality
        self.reset_conversation()

