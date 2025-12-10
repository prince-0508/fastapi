"""
Utility functions for chatbot functionality
"""

import asyncio
from typing import Optional
from app.services.chatbot_service import get_chatbot, create_chatbot

def create_text_chatbot(model_name: str = "llama3.1", temperature: float = 0):
    """
    Create a text-based chatbot function
    
    Args:
        model_name: Name of the Ollama model to use (default: "llama3.1")
        temperature: Temperature for the model (0-1, default: 0)
        
    Returns:
        Chatbot function that can be called with messages
    """
    try:
        chatbot = create_chatbot(model_name=model_name, temperature=temperature)
        
        def chatbot_function(message: str, conversation_history: Optional[list] = None) -> str:
            """
            Simple chatbot function
            
            Args:
                message: User's message
                conversation_history: Optional conversation history
                
            Returns:
                Bot response
            """
            try:
                # Use asyncio to run the async chat method
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                response = loop.run_until_complete(chatbot.chat(message, conversation_history))
                loop.close()
                return response
            except Exception as e:
                return f"Error: {str(e)}"
        
        return chatbot_function
        
    except Exception as e:
        print(f"Failed to create chatbot: {e}")
        return None

def create_simple_chatbot(model_name: str = "llama3.1", temperature: float = 0):
    """
    Create a simple text-based chatbot function (without conversation history)
    
    Args:
        model_name: Name of the Ollama model to use (default: "llama3.1")
        temperature: Temperature for the model (0-1, default: 0)
        
    Returns:
        Simple chatbot function
    """
    try:
        chatbot = create_chatbot(model_name=model_name, temperature=temperature)
        
        def simple_chatbot_function(message: str) -> str:
            """
            Simple chatbot function without conversation history
            
            Args:
                message: User's message
                
            Returns:
                Bot response
            """
            try:
                return chatbot.simple_chat(message)
            except Exception as e:
                return f"Error: {str(e)}"
        
        return simple_chatbot_function
        
    except Exception as e:
        print(f"Failed to create simple chatbot: {e}")
        return None

# Example usage functions
def example_usage():
    """Example of how to use the chatbot functions"""
    print("=== Chatbot Utility Examples ===")
    
    # Create a simple chatbot
    print("\n1. Creating a simple chatbot...")
    simple_bot = create_simple_chatbot()
    
    if simple_bot:
        response = simple_bot("Hello, how are you?")
        print(f"Bot: {response}")
        
        response = simple_bot("What is Python?")
        print(f"Bot: {response}")
    
    # Create a chatbot with conversation history
    print("\n2. Creating a chatbot with conversation history...")
    chat_bot = create_text_chatbot()
    
    if chat_bot:
        conversation = []
        
        # First message
        response1 = chat_bot("My name is Alice", conversation)
        print(f"User: My name is Alice")
        print(f"Bot: {response1}")
        
        # Add to conversation history
        conversation.append({"role": "human", "content": "My name is Alice"})
        conversation.append({"role": "ai", "content": response1})
        
        # Second message with context
        response2 = chat_bot("What's my name?", conversation)
        print(f"User: What's my name?")
        print(f"Bot: {response2}")

if __name__ == "__main__":
    example_usage()
