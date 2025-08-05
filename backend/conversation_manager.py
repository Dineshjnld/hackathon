"""
Conversation Manager for Visual Understanding Chat Assistant
Handles conversation state, persistence, and context management
"""

import json
import asyncio
import sqlite3
import aiosqlite
from typing import List, Dict, Optional, Any
from datetime import datetime

from .models import (
    VideoAnalysisResult, ConversationTurn, ConversationContext,
    SessionInfo, VideoEvent, GuidelineAdherence
)


class ConversationManager:
    """
    Manages conversation state and persistence
    Handles multi-turn conversations with context retention
    """
    
    def __init__(self, db_path: str = "conversations.db"):
        self.db_path = db_path
        self.sessions: Dict[str, ConversationContext] = {}
        asyncio.create_task(self.initialize_database())
    
    async def initialize_database(self):
        """Initialize SQLite database for conversation persistence"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Create sessions table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS sessions (
                        session_id TEXT PRIMARY KEY,
                        created_at TEXT NOT NULL,
                        last_activity TEXT NOT NULL,
                        video_count INTEGER DEFAULT 0,
                        message_count INTEGER DEFAULT 0,
                        status TEXT DEFAULT 'active'
                    )
                """)
                
                # Create video analyses table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS video_analyses (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        filename TEXT NOT NULL,
                        duration REAL NOT NULL,
                        summary TEXT NOT NULL,
                        events_json TEXT NOT NULL,
                        guideline_adherence_json TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        FOREIGN KEY (session_id) REFERENCES sessions (session_id)
                    )
                """)
                
                # Create conversation turns table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS conversation_turns (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        user_message TEXT NOT NULL,
                        ai_response TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        context_length INTEGER DEFAULT 0,
                        FOREIGN KEY (session_id) REFERENCES sessions (session_id)
                    )
                """)
                
                # Create video frames table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS video_frames (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        video_analysis_id INTEGER NOT NULL,
                        frame_number INTEGER NOT NULL,
                        timestamp REAL NOT NULL,
                        frame_path TEXT NOT NULL,
                        description TEXT,
                        FOREIGN KEY (video_analysis_id) REFERENCES video_analyses (id)
                    )
                """)
                
                await db.commit()
                print("Database initialized successfully")
                
        except Exception as e:
            print(f"Error initializing database: {str(e)}")
    
    async def create_session(self, session_id: str) -> SessionInfo:
        """Create a new conversation session"""
        try:
            now = datetime.now().isoformat()
            
            session_info = SessionInfo(
                session_id=session_id,
                created_at=now,
                last_activity=now,
                video_count=0,
                message_count=0,
                status="active"
            )
            
            # Initialize in-memory session
            self.sessions[session_id] = ConversationContext(
                session_id=session_id,
                video_analysis=None,
                conversation_history=[],
                last_updated=now
            )
            
            # Persist to database
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT OR REPLACE INTO sessions 
                    (session_id, created_at, last_activity, video_count, message_count, status)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (session_id, now, now, 0, 0, "active"))
                await db.commit()
            
            print(f"Created session: {session_id}")
            return session_info
            
        except Exception as e:
            print(f"Error creating session: {str(e)}")
            raise e
    
    async def get_session_info(self, session_id: str) -> Optional[SessionInfo]:
        """Get session information"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute("""
                    SELECT session_id, created_at, last_activity, video_count, message_count, status
                    FROM sessions WHERE session_id = ?
                """, (session_id,)) as cursor:
                    row = await cursor.fetchone()
                    
                    if row:
                        return SessionInfo(
                            session_id=row[0],
                            created_at=row[1],
                            last_activity=row[2],
                            video_count=row[3],
                            message_count=row[4],
                            status=row[5]
                        )
                    return None
                    
        except Exception as e:
            print(f"Error getting session info: {str(e)}")
            return None
    
    async def update_session_activity(self, session_id: str):
        """Update last activity timestamp for a session"""
        try:
            now = datetime.now().isoformat()
            
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    UPDATE sessions SET last_activity = ? WHERE session_id = ?
                """, (now, session_id))
                await db.commit()
                
            # Update in-memory session
            if session_id in self.sessions:
                self.sessions[session_id].last_updated = now
                
        except Exception as e:
            print(f"Error updating session activity: {str(e)}")
    
    async def add_video_analysis(self, session_id: str, analysis: VideoAnalysisResult):
        """Add video analysis to a session"""
        try:
            # Ensure session exists
            if session_id not in self.sessions:
                await self.create_session(session_id)
            
            # Update in-memory session
            self.sessions[session_id].video_analysis = analysis
            self.sessions[session_id].last_updated = datetime.now().isoformat()
            
            # Serialize complex objects to JSON
            events_json = json.dumps([{
                "event_type": event.event_type,
                "timestamp": event.timestamp,
                "confidence": event.confidence,
                "description": event.description,
                "guideline_violation": event.guideline_violation
            } for event in analysis.events_detected])
            
            guideline_adherence_json = json.dumps({
                "overall_score": analysis.guideline_adherence.overall_score,
                "violations": [{
                    "event_type": v.event_type,
                    "timestamp": v.timestamp,
                    "confidence": v.confidence,
                    "description": v.description,
                    "guideline_violation": v.guideline_violation
                } for v in analysis.guideline_adherence.violations],
                "adherence_points": [{
                    "event_type": ap.event_type,
                    "timestamp": ap.timestamp,
                    "confidence": ap.confidence,
                    "description": ap.description,
                    "guideline_violation": ap.guideline_violation
                } for ap in analysis.guideline_adherence.adherence_points],
                "recommendations": analysis.guideline_adherence.recommendations
            })
            
            # Persist to database
            async with aiosqlite.connect(self.db_path) as db:
                # Insert video analysis
                cursor = await db.execute("""
                    INSERT INTO video_analyses 
                    (session_id, filename, duration, summary, events_json, guideline_adherence_json, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (session_id, analysis.filename, analysis.duration, analysis.summary,
                      events_json, guideline_adherence_json, analysis.timestamp))
                
                video_analysis_id = cursor.lastrowid
                
                # Insert video frames
                for frame in analysis.key_frames:
                    await db.execute("""
                        INSERT INTO video_frames
                        (video_analysis_id, frame_number, timestamp, frame_path, description)
                        VALUES (?, ?, ?, ?, ?)
                    """, (video_analysis_id, frame.frame_number, frame.timestamp,
                          frame.frame_path, frame.description))
                
                # Update session video count
                await db.execute("""
                    UPDATE sessions SET video_count = video_count + 1, last_activity = ?
                    WHERE session_id = ?
                """, (datetime.now().isoformat(), session_id))
                
                await db.commit()
            
            print(f"Added video analysis for session {session_id}")
            
        except Exception as e:
            print(f"Error adding video analysis: {str(e)}")
            raise e
    
    async def add_conversation_turn(self, session_id: str, user_message: str, ai_response: str, timestamp: str):
        """Add a conversation turn to a session"""
        try:
            # Ensure session exists
            if session_id not in self.sessions:
                await self.create_session(session_id)
            
            # Create conversation turn
            turn = ConversationTurn(
                session_id=session_id,
                user_message=user_message,
                ai_response=ai_response,
                timestamp=timestamp,
                context_length=len(self.sessions[session_id].conversation_history)
            )
            
            # Update in-memory session
            self.sessions[session_id].conversation_history.append(turn)
            self.sessions[session_id].last_updated = timestamp
            
            # Limit conversation history to prevent excessive memory usage
            max_history = 50
            if len(self.sessions[session_id].conversation_history) > max_history:
                self.sessions[session_id].conversation_history = \
                    self.sessions[session_id].conversation_history[-max_history:]
            
            # Persist to database
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT INTO conversation_turns 
                    (session_id, user_message, ai_response, timestamp, context_length)
                    VALUES (?, ?, ?, ?, ?)
                """, (session_id, user_message, ai_response, timestamp, turn.context_length))
                
                # Update session message count
                await db.execute("""
                    UPDATE sessions SET message_count = message_count + 1, last_activity = ?
                    WHERE session_id = ?
                """, (timestamp, session_id))
                
                await db.commit()
            
            await self.update_session_activity(session_id)
            
        except Exception as e:
            print(f"Error adding conversation turn: {str(e)}")
            raise e
    
    async def get_conversation_context(self, session_id: str) -> ConversationContext:
        """Get complete conversation context for a session"""
        try:
            # Check in-memory cache first
            if session_id in self.sessions:
                return self.sessions[session_id]
            
            # Load from database
            context = await self.load_session_from_db(session_id)
            if context:
                self.sessions[session_id] = context
                return context
            
            # Create new session if not found
            await self.create_session(session_id)
            return self.sessions[session_id]
            
        except Exception as e:
            print(f"Error getting conversation context: {str(e)}")
            # Return empty context as fallback
            return ConversationContext(
                session_id=session_id,
                video_analysis=None,
                conversation_history=[],
                last_updated=datetime.now().isoformat()
            )
    
    async def load_session_from_db(self, session_id: str) -> Optional[ConversationContext]:
        """Load session data from database"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Load conversation history
                conversation_history = []
                async with db.execute("""
                    SELECT user_message, ai_response, timestamp, context_length
                    FROM conversation_turns 
                    WHERE session_id = ? 
                    ORDER BY timestamp ASC
                    LIMIT 50
                """, (session_id,)) as cursor:
                    async for row in cursor:
                        turn = ConversationTurn(
                            session_id=session_id,
                            user_message=row[0],
                            ai_response=row[1],
                            timestamp=row[2],
                            context_length=row[3]
                        )
                        conversation_history.append(turn)
                
                # Load latest video analysis
                video_analysis = None
                async with db.execute("""
                    SELECT filename, duration, summary, events_json, guideline_adherence_json, timestamp
                    FROM video_analyses 
                    WHERE session_id = ? 
                    ORDER BY timestamp DESC 
                    LIMIT 1
                """, (session_id,)) as cursor:
                    row = await cursor.fetchone()
                    if row:
                        # Deserialize events
                        events_data = json.loads(row[3])
                        events = [VideoEvent(**event_data) for event_data in events_data]
                        
                        # Deserialize guideline adherence
                        guideline_data = json.loads(row[4])
                        violations = [VideoEvent(**v) for v in guideline_data["violations"]]
                        adherence_points = [VideoEvent(**ap) for ap in guideline_data["adherence_points"]]
                        
                        guideline_adherence = GuidelineAdherence(
                            overall_score=guideline_data["overall_score"],
                            violations=violations,
                            adherence_points=adherence_points,
                            recommendations=guideline_data["recommendations"]
                        )
                        
                        # Load key frames for this analysis
                        key_frames = []
                        # Note: For simplicity, we're not loading frames here
                        # In production, you might want to load frame references
                        
                        video_analysis = VideoAnalysisResult(
                            session_id=session_id,
                            filename=row[0],
                            duration=row[1],
                            key_frames=key_frames,
                            events_detected=events,
                            summary=row[2],
                            guideline_adherence=guideline_adherence,
                            timestamp=row[5]
                        )
                
                # Check if session exists
                async with db.execute("""
                    SELECT last_activity FROM sessions WHERE session_id = ?
                """, (session_id,)) as cursor:
                    session_row = await cursor.fetchone()
                    if not session_row:
                        return None
                
                return ConversationContext(
                    session_id=session_id,
                    video_analysis=video_analysis,
                    conversation_history=conversation_history,
                    last_updated=session_row[0] if session_row else datetime.now().isoformat()
                )
                
        except Exception as e:
            print(f"Error loading session from database: {str(e)}")
            return None
    
    async def get_conversation_history(self, session_id: str, limit: int = 50) -> List[ConversationTurn]:
        """Get conversation history for a session"""
        try:
            context = await self.get_conversation_context(session_id)
            return context.conversation_history[-limit:] if context.conversation_history else []
            
        except Exception as e:
            print(f"Error getting conversation history: {str(e)}")
            return []
    
    async def clear_conversation(self, session_id: str):
        """Clear conversation history for a session"""
        try:
            # Clear in-memory session
            if session_id in self.sessions:
                self.sessions[session_id].conversation_history = []
                self.sessions[session_id].video_analysis = None
                self.sessions[session_id].last_updated = datetime.now().isoformat()
            
            # Clear database records
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("DELETE FROM conversation_turns WHERE session_id = ?", (session_id,))
                await db.execute("DELETE FROM video_frames WHERE video_analysis_id IN (SELECT id FROM video_analyses WHERE session_id = ?)", (session_id,))
                await db.execute("DELETE FROM video_analyses WHERE session_id = ?", (session_id,))
                
                # Reset session counters
                await db.execute("""
                    UPDATE sessions SET video_count = 0, message_count = 0, last_activity = ?
                    WHERE session_id = ?
                """, (datetime.now().isoformat(), session_id))
                
                await db.commit()
            
            print(f"Cleared conversation for session {session_id}")
            
        except Exception as e:
            print(f"Error clearing conversation: {str(e)}")
            raise e
    
    async def get_all_sessions(self) -> List[SessionInfo]:
        """Get information about all sessions"""
        try:
            sessions = []
            async with aiosqlite.connect(self.db_path) as db:
                async with db.execute("""
                    SELECT session_id, created_at, last_activity, video_count, message_count, status
                    FROM sessions
                    ORDER BY last_activity DESC
                """) as cursor:
                    async for row in cursor:
                        session_info = SessionInfo(
                            session_id=row[0],
                            created_at=row[1],
                            last_activity=row[2],
                            video_count=row[3],
                            message_count=row[4],
                            status=row[5]
                        )
                        sessions.append(session_info)
            
            return sessions
            
        except Exception as e:
            print(f"Error getting all sessions: {str(e)}")
            return []
    
    async def cleanup_old_sessions(self, max_age_days: int = 7):
        """Clean up old inactive sessions"""
        try:
            cutoff_date = datetime.now()
            cutoff_date = cutoff_date.replace(day=cutoff_date.day - max_age_days)
            cutoff_iso = cutoff_date.isoformat()
            
            async with aiosqlite.connect(self.db_path) as db:
                # Get sessions to clean up
                async with db.execute("""
                    SELECT session_id FROM sessions 
                    WHERE last_activity < ? AND status = 'active'
                """, (cutoff_iso,)) as cursor:
                    old_sessions = [row[0] async for row in cursor]
                
                # Clean up each old session
                for session_id in old_sessions:
                    await self.clear_conversation(session_id)
                    await db.execute("""
                        UPDATE sessions SET status = 'archived' WHERE session_id = ?
                    """, (session_id,))
                
                await db.commit()
                
                # Remove from in-memory cache
                for session_id in old_sessions:
                    if session_id in self.sessions:
                        del self.sessions[session_id]
                
                print(f"Cleaned up {len(old_sessions)} old sessions")
                
        except Exception as e:
            print(f"Error cleaning up old sessions: {str(e)}") 