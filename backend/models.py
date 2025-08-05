"""
Data models for the Visual Understanding Chat Assistant
Using Pydantic for data validation and serialization
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime

class ChatMessage(BaseModel):
    """Model for chat messages from users"""
    content: str = Field(..., description="The message content")
    timestamp: Optional[str] = Field(default=None, description="Message timestamp")
    session_id: Optional[str] = Field(default="default", description="Session identifier")

class ConversationResponse(BaseModel):
    """Model for AI responses in conversations"""
    content: str = Field(..., description="The AI response content")
    timestamp: str = Field(..., description="Response timestamp")
    session_id: str = Field(..., description="Session identifier")
    context_used: Optional[bool] = Field(default=True, description="Whether conversation context was used")

class VideoEvent(BaseModel):
    """Model for detected events in video"""
    event_type: str = Field(..., description="Type of event detected")
    timestamp: float = Field(..., description="Timestamp in video (seconds)")
    confidence: float = Field(..., description="Confidence score (0-1)")
    description: str = Field(..., description="Description of the event")
    guideline_violation: Optional[bool] = Field(default=False, description="Whether this event violates guidelines")

class VideoFrame(BaseModel):
    """Model for video frame information"""
    frame_number: int = Field(..., description="Frame number in video")
    timestamp: float = Field(..., description="Timestamp in video (seconds)")
    frame_path: str = Field(..., description="Path to extracted frame image")
    description: Optional[str] = Field(default=None, description="AI-generated description of frame")

class GuidelineAdherence(BaseModel):
    """Model for guideline adherence analysis"""
    overall_score: float = Field(..., description="Overall adherence score (0-1)")
    violations: List[VideoEvent] = Field(default=[], description="List of detected violations")
    adherence_points: List[VideoEvent] = Field(default=[], description="List of positive adherence points")
    recommendations: List[str] = Field(default=[], description="Recommendations for improvement")

class VideoAnalysisResult(BaseModel):
    """Model for complete video analysis results"""
    session_id: str = Field(..., description="Session identifier")
    filename: str = Field(..., description="Original video filename")
    duration: float = Field(..., description="Video duration in seconds")
    key_frames: List[VideoFrame] = Field(default=[], description="Extracted key frames")
    events_detected: List[VideoEvent] = Field(default=[], description="Detected events")
    summary: str = Field(..., description="AI-generated summary of video content")
    guideline_adherence: GuidelineAdherence = Field(..., description="Guideline adherence analysis")
    timestamp: str = Field(..., description="Analysis timestamp")

class ConversationTurn(BaseModel):
    """Model for a single conversation turn"""
    session_id: str = Field(..., description="Session identifier")
    user_message: str = Field(..., description="User's message")
    ai_response: str = Field(..., description="AI's response")
    timestamp: str = Field(..., description="Turn timestamp")
    context_length: Optional[int] = Field(default=0, description="Length of context used")

class ConversationContext(BaseModel):
    """Model for conversation context"""
    session_id: str = Field(..., description="Session identifier")
    video_analysis: Optional[VideoAnalysisResult] = Field(default=None, description="Associated video analysis")
    conversation_history: List[ConversationTurn] = Field(default=[], description="Previous conversation turns")
    last_updated: str = Field(..., description="Last update timestamp")

class AIAnalysisResult(BaseModel):
    """Model for AI analysis results"""
    events_detected: List[VideoEvent] = Field(default=[], description="Events detected by AI")
    summary: str = Field(..., description="AI-generated summary")
    guideline_adherence: GuidelineAdherence = Field(..., description="Guideline adherence analysis")
    confidence: float = Field(..., description="Overall confidence in analysis")
    processing_time: float = Field(..., description="Time taken for analysis")

class VideoProcessingStatus(BaseModel):
    """Model for video processing status"""
    session_id: str = Field(..., description="Session identifier")
    status: str = Field(..., description="Processing status")
    progress: float = Field(default=0.0, description="Processing progress (0-1)")
    message: str = Field(default="", description="Status message")
    timestamp: str = Field(..., description="Status timestamp")

class ErrorResponse(BaseModel):
    """Model for error responses"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")
    timestamp: str = Field(..., description="Error timestamp")

class SessionInfo(BaseModel):
    """Model for session information"""
    session_id: str = Field(..., description="Session identifier")
    created_at: str = Field(..., description="Session creation timestamp")
    last_activity: str = Field(..., description="Last activity timestamp")
    video_count: int = Field(default=0, description="Number of videos processed")
    message_count: int = Field(default=0, description="Number of messages exchanged")
    status: str = Field(default="active", description="Session status")

# Configuration models
class VideoProcessingConfig(BaseModel):
    """Configuration for video processing"""
    max_duration: int = Field(default=120, description="Maximum video duration in seconds")
    frame_extraction_rate: float = Field(default=1.0, description="Frames per second to extract")
    max_file_size: int = Field(default=100 * 1024 * 1024, description="Maximum file size in bytes")
    supported_formats: List[str] = Field(default=["mp4", "avi", "mov", "mkv"], description="Supported video formats")

class AIConfig(BaseModel):
    """Configuration for AI components"""
    model_name: str = Field(default="gpt-4-vision-preview", description="AI model to use")
    max_tokens: int = Field(default=1000, description="Maximum tokens in response")
    temperature: float = Field(default=0.7, description="Response creativity (0-1)")
    context_window: int = Field(default=10, description="Number of conversation turns to keep in context")

class AppConfig(BaseModel):
    """Overall application configuration"""
    video_processing: VideoProcessingConfig = Field(default=VideoProcessingConfig())
    ai: AIConfig = Field(default=AIConfig())
    upload_directory: str = Field(default="uploads", description="Directory for uploaded files")
    processed_directory: str = Field(default="processed", description="Directory for processed files")
    database_url: str = Field(default="sqlite:///./conversations.db", description="Database connection URL") 