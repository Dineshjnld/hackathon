"""
Visual Understanding Chat Assistant - Main API Application
This is the core FastAPI application that handles video processing, 
AI-powered visual understanding, and multi-turn conversations.
"""

import os
import asyncio
from typing import List, Dict, Optional
from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import aiofiles
import json
from datetime import datetime

from .video_processor import VideoProcessor
from .ai_agent import AIAgent
from .conversation_manager import ConversationManager
from .models import ChatMessage, VideoAnalysisResult, ConversationResponse

# Initialize FastAPI app
app = FastAPI(
    title="Visual Understanding Chat Assistant",
    description="An AI-powered assistant for video analysis and multi-turn conversations",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core components
video_processor = VideoProcessor()
ai_agent = AIAgent()
conversation_manager = ConversationManager()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.user_sessions: Dict[str, str] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections.append(websocket)
        self.user_sessions[session_id] = websocket
        
    def disconnect(self, websocket: WebSocket, session_id: str):
        self.active_connections.remove(websocket)
        if session_id in self.user_sessions:
            del self.user_sessions[session_id]

    async def send_personal_message(self, message: str, session_id: str):
        if session_id in self.user_sessions:
            websocket = self.user_sessions[session_id]
            await websocket.send_text(message)

manager = ConnectionManager()

# Ensure upload directory exists
os.makedirs("uploads", exist_ok=True)
os.makedirs("processed", exist_ok=True)

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Visual Understanding Chat Assistant API",
        "version": "1.0.0",
        "endpoints": {
            "upload_video": "/upload-video/",
            "chat": "/chat/{session_id}",
            "websocket": "/ws/{session_id}",
            "conversation_history": "/conversation/{session_id}"
        }
    }

@app.post("/upload-video/", response_model=VideoAnalysisResult)
async def upload_video(
    file: UploadFile = File(...),
    session_id: str = "default"
):
    """
    Upload and process a video file for analysis
    Maximum duration: 2 minutes
    Supported formats: mp4, avi, mov, mkv
    """
    try:
        # Validate file type
        if not file.content_type.startswith('video/'):
            raise HTTPException(status_code=400, detail="File must be a video")
        
        # Save uploaded file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{file.filename}"
        file_path = f"uploads/{filename}"
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Process video
        print(f"Processing video: {file_path}")
        analysis_result = await video_processor.process_video(file_path, session_id)
        
        # Generate AI summary and event detection
        ai_summary = await ai_agent.analyze_video(
            video_path=file_path,
            frames=analysis_result.key_frames,
            session_id=session_id
        )
        
        # Combine results
        final_result = VideoAnalysisResult(
            session_id=session_id,
            filename=filename,
            duration=analysis_result.duration,
            key_frames=analysis_result.key_frames,
            events_detected=ai_summary.events_detected,
            summary=ai_summary.summary,
            guideline_adherence=ai_summary.guideline_adherence,
            timestamp=datetime.now().isoformat()
        )
        
        # Store initial analysis in conversation
        await conversation_manager.add_video_analysis(session_id, final_result)
        
        return final_result
        
    except Exception as e:
        print(f"Error processing video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing video: {str(e)}")

@app.post("/chat/{session_id}", response_model=ConversationResponse)
async def chat_endpoint(session_id: str, message: ChatMessage):
    """
    Handle chat messages and provide AI responses with context awareness
    """
    try:
        # Get conversation context
        context = await conversation_manager.get_conversation_context(session_id)
        
        # Generate AI response
        response = await ai_agent.generate_response(
            user_message=message.content,
            context=context,
            session_id=session_id
        )
        
        # Store conversation turn
        await conversation_manager.add_conversation_turn(
            session_id=session_id,
            user_message=message.content,
            ai_response=response.content,
            timestamp=datetime.now().isoformat()
        )
        
        return response
        
    except Exception as e:
        print(f"Error in chat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time chat communication
    """
    await manager.connect(websocket, session_id)
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Process the message
            context = await conversation_manager.get_conversation_context(session_id)
            response = await ai_agent.generate_response(
                user_message=message_data["content"],
                context=context,
                session_id=session_id
            )
            
            # Store conversation
            await conversation_manager.add_conversation_turn(
                session_id=session_id,
                user_message=message_data["content"],
                ai_response=response.content,
                timestamp=datetime.now().isoformat()
            )
            
            # Send response back
            await manager.send_personal_message(
                json.dumps({
                    "type": "response",
                    "content": response.content,
                    "timestamp": datetime.now().isoformat()
                }),
                session_id
            )
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, session_id)
        print(f"Client {session_id} disconnected")

@app.get("/conversation/{session_id}")
async def get_conversation_history(session_id: str):
    """
    Retrieve conversation history for a session
    """
    try:
        history = await conversation_manager.get_conversation_history(session_id)
        return {"session_id": session_id, "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")

@app.delete("/conversation/{session_id}")
async def clear_conversation(session_id: str):
    """
    Clear conversation history for a session
    """
    try:
        await conversation_manager.clear_conversation(session_id)
        return {"message": f"Conversation history cleared for session {session_id}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing conversation: {str(e)}")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "video_processor": "active",
            "ai_agent": "active", 
            "conversation_manager": "active"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True) 