import asyncio
from typing import Any, List
from app.services.chatbot_service import get_chatbot, ChatbotService
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AgentClient:
    """Client for communicating with the AI Agent core service"""
    
    def __init__(self, model_name: str = "llama3.1", temperature: float = 0):
        """
        Initialize the agent client with chatbot service
        
        Args:
            model_name: Name of the Ollama model to use
            temperature: Temperature for the model (0-1)
        """
        try:
            self.chatbot = get_chatbot()
            logger.info("AgentClient initialized with chatbot service")
        except Exception as e:
            logger.error(f"Failed to initialize chatbot in AgentClient: {e}")
            # Fallback: create a new chatbot instance
            self.chatbot = ChatbotService(model_name=model_name, temperature=temperature)
    
    async def send_message(self, message: str, context: Any = None, conversation_history: List = None) -> str:
        """
        Send a user message to the AI agent and get the response.
        
        Args:
            message: User's message
            context: Optional context (not used in current implementation)
            conversation_history: Optional conversation history
            
        Returns:
            AI agent response
        """
        try:
            # Use the chatbot service to process the message
            response = await self.chatbot.chat(message, conversation_history)
            return response
        except Exception as e:
            logger.error(f"Error in send_message: {e}")
            return f"Sorry, I encountered an error processing your message: {str(e)}"
    
    def send_message_sync(self, message: str, context: Any = None) -> str:
        """
        Synchronous version of send_message for simple chat without conversation history
        
        Args:
            message: User's message
            context: Optional context (not used in current implementation)
            
        Returns:
            AI agent response
        """
        try:
            # Use the simple chat method
            response = self.chatbot.simple_chat(message)
            return response
        except Exception as e:
            logger.error(f"Error in send_message_sync: {e}")
            return f"Sorry, I encountered an error processing your message: {str(e)}"
    
    async def send_message_with_context(self, message: str, context: dict = None) -> str:
        """
        Send a message with additional context processing
        
        Args:
            message: User's message
            context: Additional context information
            
        Returns:
            AI agent response
        """
        try:
            # Enhance the message with context if provided
            enhanced_message = message
            if context:
                context_str = " ".join([f"{k}: {v}" for k, v in context.items()])
                enhanced_message = f"Context: {context_str}\n\nUser message: {message}"
            
            response = await self.chatbot.chat(enhanced_message)
            return response
        except Exception as e:
            logger.error(f"Error in send_message_with_context: {e}")
            return f"Sorry, I encountered an error processing your message: {str(e)}"
