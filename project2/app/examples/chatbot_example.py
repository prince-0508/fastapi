"""
Example script demonstrating how to use the chatbot service
"""

import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.chatbot_service import ChatbotService, create_chatbot, get_chatbot
from services.agent_client import AgentClient

async def example_chatbot_usage():
    """Example of using the chatbot service directly"""
    print("=== Chatbot Service Example ===")
    
    # Create a chatbot instance
    chatbot = create_chatbot(model_name="llama3.1", temperature=0)
    
    # Simple chat example
    print("\n1. Simple Chat Example:")
    response = chatbot.simple_chat("Hello, how are you?")
    print(f"Bot: {response}")
    
    # Async chat example
    print("\n2. Async Chat Example:")
    response = await chatbot.chat("What is the capital of France?")
    print(f"Bot: {response}")
    
    # Conversation with history
    print("\n3. Conversation with History:")
    conversation_history = []
    
    # First message
    response1 = await chatbot.chat("My name is John", conversation_history)
    print(f"User: My name is John")
    print(f"Bot: {response1}")
    conversation_history.extend([
        {"role": "human", "content": "My name is John"},
        {"role": "ai", "content": response1}
    ])
    
    # Second message with context
    response2 = await chatbot.chat("What's my name?", conversation_history)
    print(f"User: What's my name?")
    print(f"Bot: {response2}")

async def example_agent_client_usage():
    """Example of using the agent client"""
    print("\n=== Agent Client Example ===")
    
    # Create agent client
    agent = AgentClient(model_name="llama3.1", temperature=0)
    
    # Simple message
    print("\n1. Simple Message:")
    response = await agent.send_message("Tell me a joke")
    print(f"Agent: {response}")
    
    # Message with context
    print("\n2. Message with Context:")
    context = {"user_id": "123", "session": "demo"}
    response = await agent.send_message_with_context("Hello", context)
    print(f"Agent: {response}")
    
    # Synchronous message
    print("\n3. Synchronous Message:")
    response = agent.send_message_sync("What is 2+2?")
    print(f"Agent: {response}")

def main():
    """Main function to run examples"""
    print("Starting chatbot examples...")
    
    try:
        # Run async examples
        asyncio.run(example_chatbot_usage())
        asyncio.run(example_agent_client_usage())
        
        print("\n=== Examples completed successfully! ===")
        
    except Exception as e:
        print(f"Error running examples: {e}")
        print("Make sure you have Ollama installed and the llama3.1 model available.")
        print("You can install Ollama from: https://ollama.ai/")
        print("Then run: ollama pull llama3.1")

if __name__ == "__main__":
    main()
