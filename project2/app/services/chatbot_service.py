from typing import Annotated, List
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
import asyncio
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class State(TypedDict):
    """State for the chatbot graph"""
    messages: Annotated[List, add_messages]

class ChatbotService:
    """Service for handling text-based chatbot functionality"""
    
    def __init__(self, model_name: str = "llama3.1", temperature: float = 0):
        """
        Initialize the chatbot service
        
        Args:
            model_name: Name of the Ollama model to use
            temperature: Temperature for the model (0-1)
        """
        self.model_name = model_name
        self.temperature = temperature
        self.llm = None
        self.graph = None
        self._initialize_llm()
        self._build_graph()
    
    def _initialize_llm(self):
        """Initialize the Ollama LLM"""
        try:
            self.llm = ChatOllama(
                model=self.model_name,
                temperature=self.temperature,
                validate_model_on_init=True
            )
            logger.info(f"Successfully initialized LLM with model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            # Fallback to a default model or raise the error
            raise e
    
    def _build_graph(self):
        """Build the LangGraph for the chatbot"""
        try:
            # Create the graph builder
            graph_builder = StateGraph(State)
            
            # Add the chatbot node
            graph_builder.add_node("chatbot", self._chatbot_node)
            
            # Add edges
            graph_builder.add_edge(START, "chatbot")
            graph_builder.add_edge("chatbot", END)
            
            # Compile the graph
            self.graph = graph_builder.compile()
            logger.info("Successfully built and compiled the chatbot graph")
        except Exception as e:
            logger.error(f"Failed to build graph: {e}")
            raise e
    
    def _chatbot_node(self, state: State) -> State:
        """
        Chatbot node function that processes messages
        
        Args:
            state: Current state containing messages
            
        Returns:
            Updated state with AI response
        """
        try:
            # Get the latest human message
            messages = state["messages"]
            if not messages:
                return state
            
            # Get the last message
            last_message = messages[-1]
            
            # If it's already an AI message, don't process it again
            if isinstance(last_message, AIMessage):
                return state
            
            # Generate response using the LLM
            response = self.llm.invoke(messages)
            
            # Add the AI response to messages
            return {"messages": [response]}
            
        except Exception as e:
            logger.error(f"Error in chatbot node: {e}")
            # Return an error message
            error_response = AIMessage(content=f"Sorry, I encountered an error: {str(e)}")
            return {"messages": [error_response]}
    
    async def chat(self, message: str, conversation_history: List = None) -> str:
        """
        Process a chat message and return the response
        
        Args:
            message: User's message
            conversation_history: Optional conversation history
            
        Returns:
            AI response as string
        """
        try:
            # Prepare initial state
            initial_state = {"messages": []}
            
            # Add conversation history if provided
            if conversation_history:
                initial_state["messages"] = conversation_history
            
            # Add the new user message
            user_message = HumanMessage(content=message)
            initial_state["messages"].append(user_message)
            
            # Run the graph
            result = self.graph.invoke(initial_state)
            
            # Get the last AI message
            messages = result["messages"]
            if messages and isinstance(messages[-1], AIMessage):
                return messages[-1].content
            else:
                return "Sorry, I couldn't generate a response."
                
        except Exception as e:
            logger.error(f"Error in chat method: {e}")
            return f"Sorry, I encountered an error: {str(e)}"
    
    def simple_chat(self, message: str) -> str:
        """
        Simple chat method without conversation history
        
        Args:
            message: User's message
            
        Returns:
            AI response as string
        """
        try:
            messages = [
                ("system", "You are a helpful assistant. Provide clear and concise responses."),
                ("human", message)
            ]
            
            response = self.llm.invoke(messages)
            return response.content
            
        except Exception as e:
            logger.error(f"Error in simple_chat: {e}")
            return f"Sorry, I encountered an error: {str(e)}"

# Global chatbot instance
_chatbot_instance = None

def get_chatbot() -> ChatbotService:
    """Get or create the global chatbot instance"""
    global _chatbot_instance
    if _chatbot_instance is None:
        _chatbot_instance = ChatbotService()
    return _chatbot_instance

def create_chatbot(model_name: str = "llama3.1", temperature: float = 0) -> ChatbotService:
    """
    Create a new chatbot instance
    
    Args:
        model_name: Name of the Ollama model to use
        temperature: Temperature for the model (0-1)
        
    Returns:
        New ChatbotService instance
    """
    return ChatbotService(model_name=model_name, temperature=temperature)
