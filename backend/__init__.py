"""
Visual Understanding Chat Assistant Backend
A FastAPI-based backend for video processing and AI-powered chat
"""

__version__ = "1.0.0"
__author__ = "Visual Understanding Chat Assistant Team"

from .main import app
from .models import *
from .video_processor import VideoProcessor
from .ai_agent import AIAgent
from .conversation_manager import ConversationManager

__all__ = [
    "app",
    "VideoProcessor", 
    "AIAgent",
    "ConversationManager"
] 