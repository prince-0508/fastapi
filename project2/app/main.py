# # from fastapi import FastAPI

# # app = FastAPI(title="My FastAPI Backend")

# # @app.get("/")
# # def read_root():
# #     return {"message": "Hello, FastAPI is running!"}

# # @app.get("/items/{item_id}")
# # def read_item(item_id: int, q: str | None = None):
# #     return {"item_id": item_id, "query": q}



# from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
# from pydantic import BaseModel
# from fastapi.middleware.cors import CORSMiddleware
# from app.services.agent_client import AgentClient
# import asyncio

# app = FastAPI()

# # Allow CORS for frontend domain
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "https://your-frontend-domain.com"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# agent_client = AgentClient()

# # Request model for chat endpoint
# class ChatRequest(BaseModel):
#     message: str

# # REST endpoint for chat message
# @app.post("/api/chat")
# async def chat_endpoint(request: ChatRequest):
#     try:
#         response = await agent_client.send_message(request.message)
#         return {"response": response}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# # WebSocket endpoint for chat
# @app.websocket("/ws/chat")
# async def websocket_chat(websocket: WebSocket):
#     await websocket.accept()
#     try:
#         while True:
#             user_message = await websocket.receive_text()
#             response = await agent_client.send_message(user_message)
#             await websocket.send_text(response)
#     except WebSocketDisconnect:
#         print("WebSocket disconnected")


from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
from sqlmodel import select

from app.services.agent_client import AgentClient
from app.core.database import init_db, get_session
from app.models.message import Message, new_conversation_id

app = FastAPI()

# Allow CORS for frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://your-frontend-domain.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent_client = AgentClient()

# Request/response models
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str

@app.on_event("startup")
def on_startup():
    init_db()

# REST endpoint for chat message
@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        conv_id = request.conversation_id or new_conversation_id()

        # Store user message
        with get_session() as session:
            session.add(Message(conversation_id=conv_id, role="human", content=request.message))
            session.commit()

        # Get bot response
        response = await agent_client.send_message(request.message)

        # Store bot message
        with get_session() as session:
            session.add(Message(conversation_id=conv_id, role="ai", content=response))
            session.commit()

        return {"response": response, "conversation_id": conv_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# WebSocket endpoint for chat (stateless stream demo)
@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            user_message = await websocket.receive_text()
            response = await agent_client.send_message(user_message)
            await websocket.send_text(response)
    except WebSocketDisconnect:
        print("WebSocket disconnected")

# Fetch conversation history
@app.get("/api/conversations/{conversation_id}")
def get_conversation(conversation_id: str):
    try:
        with get_session() as session:
            stmt = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.asc())
            messages = session.exec(stmt).all()
            return {"conversation_id": conversation_id, "messages": [m.model_dump() for m in messages]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# List recent conversation IDs
@app.get("/api/conversations")
def list_conversations(limit: int = 20):
    try:
        with get_session() as session:
            stmt = select(Message.conversation_id, Message.created_at).order_by(Message.created_at.desc())
            seen = set()
            ids = []
            for conv_id, _ in session.exec(stmt).all():
                if conv_id not in seen:
                    seen.add(conv_id)
                    ids.append(conv_id)
                if len(ids) >= limit:
                    break
            return {"conversations": ids}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))