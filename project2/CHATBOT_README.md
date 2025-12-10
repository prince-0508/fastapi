# Chatbot Integration Guide

This guide explains how to use the text-based chatbot functionality integrated with your FastAPI application.

## Prerequisites

1. **Install Ollama**: Download and install Ollama from [https://ollama.ai/](https://ollama.ai/)
2. **Pull a model**: Run `ollama pull llama3.1` (or any other model you prefer)
3. **Install dependencies**: Run `pip install -r requirements.txt`

## Quick Start

### 1. Using the Agent Client (Recommended)

The `AgentClient` is already integrated with your FastAPI endpoints and provides the easiest way to use the chatbot:

```python
from app.services.agent_client import AgentClient

# Create an agent client
agent = AgentClient()

# Send a message (async)
response = await agent.send_message("Hello, how are you?")
print(response)

# Send a message (sync)
response = agent.send_message_sync("What is Python?")
print(response)

# Send a message with context
context = {"user_id": "123", "session": "demo"}
response = await agent.send_message_with_context("Hello", context)
print(response)
```

### 2. Using the Chatbot Service Directly

For more control, you can use the `ChatbotService` directly:

```python
from app.services.chatbot_service import create_chatbot

# Create a chatbot instance
chatbot = create_chatbot(model_name="llama3.1", temperature=0)

# Simple chat (no conversation history)
response = chatbot.simple_chat("Hello, how are you?")
print(response)

# Chat with conversation history
conversation_history = []
response = await chatbot.chat("My name is John", conversation_history)
print(response)
```

### 3. Using the Utility Functions

For the simplest usage, use the utility functions:

```python
from app.utils.chatbot_utils import create_simple_chatbot, create_text_chatbot

# Create a simple chatbot
simple_bot = create_simple_chatbot()
response = simple_bot("Hello!")
print(response)

# Create a chatbot with conversation history
chat_bot = create_text_chatbot()
conversation = []
response = chat_bot("My name is Alice", conversation)
print(response)
```

## API Endpoints

Your FastAPI application now includes these endpoints:

### REST API
- `POST /api/chat` - Send a chat message and get a response

### WebSocket
- `WS /ws/chat` - Real-time chat via WebSocket

Example usage with curl:
```bash
curl -X POST "http://localhost:8000/api/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "Hello, how are you?"}'
```

## Configuration

### Model Selection
You can use different Ollama models by specifying the `model_name` parameter:

```python
# Use different models
agent = AgentClient(model_name="llama3.1")  # Default
agent = AgentClient(model_name="llama3.2")  # Alternative
agent = AgentClient(model_name="granite3.2:8b")  # IBM model
```

### Temperature Control
Control the creativity of responses with the `temperature` parameter (0.0 = deterministic, 1.0 = very creative):

```python
# More deterministic responses
agent = AgentClient(temperature=0.0)

# More creative responses
agent = AgentClient(temperature=0.7)
```

## Running the Application

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start Ollama** (if not already running):
   ```bash
   ollama serve
   ```

3. **Run the FastAPI application**:
   ```bash
   uvicorn app.main:app --reload
   ```

4. **Test the chatbot**:
   - Visit `http://localhost:8000/docs` for the API documentation
   - Use the `/api/chat` endpoint to send messages
   - Connect to `/ws/chat` for WebSocket chat

## Examples

### Running the Example Script
```bash
python app/examples/chatbot_example.py
```

### Testing with Python
```python
import asyncio
from app.services.agent_client import AgentClient

async def test_chat():
    agent = AgentClient()
    response = await agent.send_message("Hello, tell me a joke!")
    print(response)

# Run the test
asyncio.run(test_chat())
```

## Troubleshooting

### Common Issues

1. **"Model not found" error**:
   - Make sure Ollama is running: `ollama serve`
   - Pull the required model: `ollama pull llama3.1`

2. **Connection errors**:
   - Check if Ollama is running on the default port (11434)
   - Verify the model name is correct

3. **Import errors**:
   - Make sure all dependencies are installed: `pip install -r requirements.txt`
   - Check your Python path includes the app directory

### Logging

The application includes logging to help debug issues. Check the console output for error messages and warnings.

## Advanced Usage

### Custom Prompts
You can modify the system prompt in the `ChatbotService` class to customize the bot's behavior:

```python
# In chatbot_service.py, modify the simple_chat method
messages = [
    ("system", "You are a helpful coding assistant specialized in Python."),
    ("human", message)
]
```

### Conversation Management
For applications requiring conversation history, use the `conversation_history` parameter:

```python
conversation = []
response1 = await agent.send_message("Hello", conversation)
conversation.append({"role": "human", "content": "Hello"})
conversation.append({"role": "ai", "content": response1})

response2 = await agent.send_message("What did I just say?", conversation)
```

This integration provides a robust, production-ready chatbot system that can be easily extended and customized for your specific needs.
