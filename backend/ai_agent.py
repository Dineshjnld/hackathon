"""
AI Agent Module for Visual Understanding Chat Assistant
Handles AI-powered visual analysis, event detection, and conversational responses
"""

import os
import base64
import asyncio
import time
from typing import List, Dict, Optional, Any
from datetime import datetime
import openai
from openai import AsyncOpenAI

from .models import (
    VideoFrame, VideoEvent, GuidelineAdherence, AIAnalysisResult,
    ConversationResponse, ConversationContext, AIConfig
)


class AIAgent:
    """
    AI Agent for visual understanding and conversation management
    Uses GPT-4V for visual analysis and GPT-4 for conversational responses
    """
    
    def __init__(self, config: Optional[AIConfig] = None):
        self.config = config or AIConfig()
        
        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        self.client = AsyncOpenAI(api_key=api_key)
        
        # System prompts for different tasks
        self.visual_analysis_prompt = """
You are an expert visual analysis assistant. Your task is to analyze video frames and identify:

1. **Events and Activities**: Describe what is happening in each frame
2. **Object Detection**: Identify people, vehicles, objects, and their interactions
3. **Guideline Adherence**: Look for compliance or violations of safety/traffic rules
4. **Temporal Patterns**: Notice changes and patterns across frames

For each significant event you detect, provide:
- Event type (e.g., "vehicle_movement", "pedestrian_crossing", "traffic_violation")
- Confidence level (0.0 to 1.0)
- Clear description
- Whether it represents a guideline violation

Focus particularly on:
- Traffic violations (running red lights, speeding, wrong lane usage)
- Safety violations (not wearing seatbelts, unsafe driving)
- Pedestrian behavior (jaywalking, proper crosswalk usage)
- General compliance with visible rules and regulations

Provide a comprehensive summary and actionable insights.
"""
        
        self.conversation_prompt = """
You are a helpful AI assistant specializing in visual content analysis. You have access to detailed video analysis results and can engage in multi-turn conversations about the content.

Key capabilities:
- Answer questions about detected events and their timestamps
- Explain guideline violations and adherence patterns
- Provide insights about video content and patterns
- Clarify analysis results and methodology
- Suggest improvements or recommendations

Always reference specific timestamps and evidence from the video analysis when answering questions. Be conversational but precise.
"""
    
    async def encode_image_base64(self, image_path: str) -> str:
        """Convert image to base64 for OpenAI API"""
        try:
            with open(image_path, "rb") as image_file:
                encoded = base64.b64encode(image_file.read()).decode('utf-8')
                return f"data:image/jpeg;base64,{encoded}"
        except Exception as e:
            print(f"Error encoding image {image_path}: {str(e)}")
            return ""
    
    async def analyze_single_frame(self, frame: VideoFrame) -> Dict[str, Any]:
        """Analyze a single video frame using GPT-4V"""
        try:
            # Encode image
            image_data = await self.encode_image_base64(frame.frame_path)
            if not image_data:
                return {"error": "Failed to encode image"}
            
            # Create analysis prompt
            prompt = f"""
Analyze this video frame captured at timestamp {frame.timestamp:.2f} seconds.

Please provide:
1. A detailed description of what you see
2. Any notable events or activities
3. Objects and people present
4. Potential safety or guideline concerns
5. Overall scene assessment

Format your response as a structured analysis.
"""
            
            # Call GPT-4V
            response = await self.client.chat.completions.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "system",
                        "content": self.visual_analysis_prompt
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": image_data}}
                        ]
                    }
                ],
                max_tokens=500,
                temperature=self.config.temperature
            )
            
            analysis = response.choices[0].message.content
            
            return {
                "timestamp": frame.timestamp,
                "frame_number": frame.frame_number,
                "analysis": analysis,
                "frame_path": frame.frame_path
            }
            
        except Exception as e:
            print(f"Error analyzing frame: {str(e)}")
            return {"error": str(e), "timestamp": frame.timestamp}
    
    async def analyze_frames_batch(self, frames: List[VideoFrame]) -> List[Dict[str, Any]]:
        """Analyze multiple frames in parallel"""
        try:
            # Limit concurrent requests to avoid rate limits
            semaphore = asyncio.Semaphore(3)
            
            async def analyze_with_semaphore(frame):
                async with semaphore:
                    return await self.analyze_single_frame(frame)
            
            # Process frames in parallel
            results = await asyncio.gather(*[
                analyze_with_semaphore(frame) for frame in frames
            ], return_exceptions=True)
            
            # Filter out exceptions and return valid results
            valid_results = []
            for result in results:
                if isinstance(result, dict) and "error" not in result:
                    valid_results.append(result)
                elif isinstance(result, Exception):
                    print(f"Frame analysis failed: {str(result)}")
            
            return valid_results
            
        except Exception as e:
            print(f"Error in batch frame analysis: {str(e)}")
            return []
    
    def extract_events_from_analysis(self, frame_analyses: List[Dict[str, Any]]) -> List[VideoEvent]:
        """Extract structured events from frame analysis results"""
        events = []
        
        try:
            for analysis in frame_analyses:
                if "analysis" not in analysis:
                    continue
                
                text = analysis["analysis"].lower()
                timestamp = analysis["timestamp"]
                
                # Simple keyword-based event detection
                # In a production system, this would be more sophisticated
                detected_events = []
                
                # Traffic-related events
                if any(keyword in text for keyword in ["red light", "traffic light", "signal"]):
                    if any(violation in text for violation in ["ran", "running", "violation", "illegal"]):
                        detected_events.append({
                            "type": "traffic_violation",
                            "description": "Potential traffic light violation detected",
                            "violation": True,
                            "confidence": 0.7
                        })
                    else:
                        detected_events.append({
                            "type": "traffic_compliance",
                            "description": "Traffic light adherence observed",
                            "violation": False,
                            "confidence": 0.6
                        })
                
                # Vehicle events
                if any(keyword in text for keyword in ["car", "vehicle", "truck", "bus"]):
                    if any(behavior in text for behavior in ["speeding", "fast", "aggressive"]):
                        detected_events.append({
                            "type": "vehicle_violation",
                            "description": "Potentially unsafe vehicle behavior",
                            "violation": True,
                            "confidence": 0.6
                        })
                    elif "moving" in text or "driving" in text:
                        detected_events.append({
                            "type": "vehicle_movement",
                            "description": "Normal vehicle movement",
                            "violation": False,
                            "confidence": 0.8
                        })
                
                # Pedestrian events
                if any(keyword in text for keyword in ["pedestrian", "person", "walking"]):
                    if any(violation in text for violation in ["jaywalking", "crossing illegally", "unsafe"]):
                        detected_events.append({
                            "type": "pedestrian_violation",
                            "description": "Unsafe pedestrian behavior",
                            "violation": True,
                            "confidence": 0.7
                        })
                    elif "crosswalk" in text or "crossing" in text:
                        detected_events.append({
                            "type": "pedestrian_crossing",
                            "description": "Pedestrian crossing detected",
                            "violation": False,
                            "confidence": 0.8
                        })
                
                # Convert to VideoEvent objects
                for event_data in detected_events:
                    event = VideoEvent(
                        event_type=event_data["type"],
                        timestamp=timestamp,
                        confidence=event_data["confidence"],
                        description=event_data["description"],
                        guideline_violation=event_data["violation"]
                    )
                    events.append(event)
            
            return events
            
        except Exception as e:
            print(f"Error extracting events: {str(e)}")
            return []
    
    def generate_guideline_analysis(self, events: List[VideoEvent]) -> GuidelineAdherence:
        """Generate guideline adherence analysis from detected events"""
        try:
            violations = [event for event in events if event.guideline_violation]
            adherence_points = [event for event in events if not event.guideline_violation]
            
            # Calculate overall score
            total_events = len(events)
            if total_events == 0:
                overall_score = 1.0
            else:
                violation_weight = len(violations) * 2  # Violations have more weight
                adherence_weight = len(adherence_points)
                overall_score = max(0.0, (adherence_weight - violation_weight) / total_events)
            
            # Generate recommendations
            recommendations = []
            if violations:
                recommendations.append("Review and address identified safety violations")
                recommendations.append("Implement additional safety monitoring measures")
            
            if overall_score < 0.5:
                recommendations.append("Consider additional training on guideline compliance")
            elif overall_score > 0.8:
                recommendations.append("Excellent compliance - maintain current standards")
            
            return GuidelineAdherence(
                overall_score=overall_score,
                violations=violations,
                adherence_points=adherence_points,
                recommendations=recommendations
            )
            
        except Exception as e:
            print(f"Error generating guideline analysis: {str(e)}")
            return GuidelineAdherence(
                overall_score=0.0,
                violations=[],
                adherence_points=[],
                recommendations=["Error analyzing guidelines"]
            )
    
    async def generate_summary(self, frame_analyses: List[Dict[str, Any]], events: List[VideoEvent]) -> str:
        """Generate a comprehensive summary using GPT-4"""
        try:
            # Prepare context for summary generation
            analysis_text = "\n".join([
                f"Frame {a.get('frame_number', 'unknown')} ({a.get('timestamp', 0):.1f}s): {a.get('analysis', 'No analysis')}"
                for a in frame_analyses if 'analysis' in a
            ])
            
            events_text = "\n".join([
                f"Event: {e.event_type} at {e.timestamp:.1f}s - {e.description} (Confidence: {e.confidence:.2f})"
                for e in events
            ])
            
            prompt = f"""
Based on the following video analysis, generate a comprehensive summary:

FRAME ANALYSES:
{analysis_text}

DETECTED EVENTS:
{events_text}

Please provide:
1. An overall summary of the video content
2. Key events and their significance
3. Safety and guideline observations
4. Notable patterns or trends
5. Any recommendations

Keep the summary concise but informative, highlighting the most important findings.
"""
            
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing video content and generating comprehensive summaries."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error generating summary: {str(e)}")
            return f"Summary generation failed: {str(e)}"
    
    async def analyze_video(self, video_path: str, frames: List[VideoFrame], session_id: str) -> AIAnalysisResult:
        """Main video analysis pipeline"""
        start_time = time.time()
        
        try:
            print(f"Starting AI analysis for {len(frames)} frames")
            
            # Analyze frames
            frame_analyses = await self.analyze_frames_batch(frames)
            
            # Extract events
            events = self.extract_events_from_analysis(frame_analyses)
            
            # Generate guideline analysis
            guideline_adherence = self.generate_guideline_analysis(events)
            
            # Generate summary
            summary = await self.generate_summary(frame_analyses, events)
            
            processing_time = time.time() - start_time
            
            # Calculate overall confidence
            if events:
                overall_confidence = sum(event.confidence for event in events) / len(events)
            else:
                overall_confidence = 0.5
            
            print(f"AI analysis completed in {processing_time:.2f}s - {len(events)} events detected")
            
            return AIAnalysisResult(
                events_detected=events,
                summary=summary,
                guideline_adherence=guideline_adherence,
                confidence=overall_confidence,
                processing_time=processing_time
            )
            
        except Exception as e:
            print(f"Error in AI video analysis: {str(e)}")
            return AIAnalysisResult(
                events_detected=[],
                summary=f"Analysis failed: {str(e)}",
                guideline_adherence=GuidelineAdherence(
                    overall_score=0.0,
                    violations=[],
                    adherence_points=[],
                    recommendations=["Analysis failed - please try again"]
                ),
                confidence=0.0,
                processing_time=time.time() - start_time
            )
    
    async def generate_response(self, user_message: str, context: ConversationContext, session_id: str) -> ConversationResponse:
        """Generate conversational response with video analysis context"""
        try:
            # Prepare context for conversation
            context_text = ""
            
            if context.video_analysis:
                context_text += f"""
VIDEO ANALYSIS CONTEXT:
- Video: {context.video_analysis.filename} ({context.video_analysis.duration:.1f}s)
- Events detected: {len(context.video_analysis.events_detected)}
- Guideline adherence score: {context.video_analysis.guideline_adherence.overall_score:.2f}
- Summary: {context.video_analysis.summary}

DETECTED EVENTS:
"""
                for event in context.video_analysis.events_detected:
                    context_text += f"- {event.event_type} at {event.timestamp:.1f}s: {event.description}\n"
            
            # Add conversation history
            if context.conversation_history:
                context_text += "\nRECENT CONVERSATION:\n"
                for turn in context.conversation_history[-self.config.context_window:]:
                    context_text += f"User: {turn.user_message}\nAssistant: {turn.ai_response}\n"
            
            # Generate response
            messages = [
                {"role": "system", "content": self.conversation_prompt},
                {"role": "system", "content": f"Context: {context_text}"},
                {"role": "user", "content": user_message}
            ]
            
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            
            return ConversationResponse(
                content=response.choices[0].message.content,
                timestamp=datetime.now().isoformat(),
                session_id=session_id,
                context_used=bool(context_text)
            )
            
        except Exception as e:
            print(f"Error generating response: {str(e)}")
            return ConversationResponse(
                content=f"I apologize, but I encountered an error while processing your request: {str(e)}",
                timestamp=datetime.now().isoformat(),
                session_id=session_id,
                context_used=False
            ) 