"""
Video Processing Module for Visual Understanding Chat Assistant
Handles video upload, frame extraction, and basic video analysis
"""

import cv2
import os
import asyncio
import numpy as np
from typing import List, Tuple, Optional
from datetime import datetime
import aiofiles
from moviepy.editor import VideoFileClip

from .models import VideoFrame, VideoAnalysisResult, VideoProcessingConfig


class VideoProcessor:
    """
    Handles video processing tasks including:
    - Video validation and metadata extraction
    - Key frame extraction at regular intervals
    - Basic video analysis and preprocessing
    """
    
    def __init__(self, config: Optional[VideoProcessingConfig] = None):
        self.config = config or VideoProcessingConfig()
        self.processed_dir = "processed"
        os.makedirs(self.processed_dir, exist_ok=True)
        
    async def validate_video(self, file_path: str) -> Tuple[bool, str]:
        """
        Validate video file format, duration, and size
        Returns: (is_valid, error_message)
        """
        try:
            # Check file exists
            if not os.path.exists(file_path):
                return False, "File does not exist"
            
            # Check file size
            file_size = os.path.getsize(file_path)
            if file_size > self.config.max_file_size:
                return False, f"File size ({file_size} bytes) exceeds maximum ({self.config.max_file_size} bytes)"
            
            # Check video format and duration
            cap = cv2.VideoCapture(file_path)
            if not cap.isOpened():
                return False, "Unable to open video file"
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            duration = frame_count / fps if fps > 0 else 0
            
            cap.release()
            
            # Check duration
            if duration > self.config.max_duration:
                return False, f"Video duration ({duration:.1f}s) exceeds maximum ({self.config.max_duration}s)"
            
            if duration <= 0:
                return False, "Invalid video duration"
            
            return True, "Video is valid"
            
        except Exception as e:
            return False, f"Error validating video: {str(e)}"
    
    async def extract_video_metadata(self, file_path: str) -> dict:
        """Extract metadata from video file"""
        try:
            cap = cv2.VideoCapture(file_path)
            
            metadata = {
                "fps": cap.get(cv2.CAP_PROP_FPS),
                "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                "duration": 0,
                "codec": "unknown"
            }
            
            # Calculate duration
            if metadata["fps"] > 0:
                metadata["duration"] = metadata["frame_count"] / metadata["fps"]
            
            cap.release()
            
            # Try to get codec info using moviepy
            try:
                clip = VideoFileClip(file_path)
                metadata["codec"] = clip.filename
                metadata["duration"] = clip.duration
                clip.close()
            except:
                pass
            
            return metadata
            
        except Exception as e:
            print(f"Error extracting metadata: {str(e)}")
            return {}
    
    async def extract_key_frames(self, file_path: str, session_id: str) -> List[VideoFrame]:
        """
        Extract key frames from video at regular intervals
        """
        try:
            cap = cv2.VideoCapture(file_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = frame_count / fps if fps > 0 else 0
            
            key_frames = []
            
            # Calculate frame extraction interval
            # Extract frames at specified rate (default 1 frame per second)
            extraction_interval = int(fps / self.config.frame_extraction_rate) if fps > 0 else 30
            
            frame_number = 0
            extracted_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Extract frame at intervals
                if frame_number % extraction_interval == 0:
                    timestamp = frame_number / fps if fps > 0 else frame_number
                    
                    # Save frame
                    frame_filename = f"{session_id}_frame_{extracted_count:04d}.jpg"
                    frame_path = os.path.join(self.processed_dir, frame_filename)
                    
                    # Resize frame if too large (for efficiency)
                    height, width = frame.shape[:2]
                    if width > 1280:
                        scale = 1280 / width
                        new_width = int(width * scale)
                        new_height = int(height * scale)
                        frame = cv2.resize(frame, (new_width, new_height))
                    
                    # Save frame
                    cv2.imwrite(frame_path, frame)
                    
                    # Create VideoFrame object
                    video_frame = VideoFrame(
                        frame_number=frame_number,
                        timestamp=timestamp,
                        frame_path=frame_path
                    )
                    
                    key_frames.append(video_frame)
                    extracted_count += 1
                
                frame_number += 1
            
            cap.release()
            print(f"Extracted {len(key_frames)} key frames from video")
            return key_frames
            
        except Exception as e:
            print(f"Error extracting key frames: {str(e)}")
            return []
    
    def detect_scene_changes(self, file_path: str, threshold: float = 0.3) -> List[float]:
        """
        Detect scene changes in video using frame difference analysis
        Returns list of timestamps where scene changes occur
        """
        try:
            cap = cv2.VideoCapture(file_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            scene_changes = []
            prev_frame = None
            frame_number = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Convert to grayscale for comparison
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.GaussianBlur(gray, (21, 21), 0)
                
                if prev_frame is not None:
                    # Calculate frame difference
                    frame_diff = cv2.absdiff(prev_frame, gray)
                    thresh = cv2.threshold(frame_diff, 25, 255, cv2.THRESH_BINARY)[1]
                    
                    # Calculate change percentage
                    change_percent = cv2.countNonZero(thresh) / (gray.shape[0] * gray.shape[1])
                    
                    # If change is significant, mark as scene change
                    if change_percent > threshold:
                        timestamp = frame_number / fps if fps > 0 else frame_number
                        scene_changes.append(timestamp)
                
                prev_frame = gray.copy()
                frame_number += 1
            
            cap.release()
            return scene_changes
            
        except Exception as e:
            print(f"Error detecting scene changes: {str(e)}")
            return []
    
    async def analyze_video_quality(self, file_path: str) -> dict:
        """
        Analyze video quality metrics
        """
        try:
            cap = cv2.VideoCapture(file_path)
            
            quality_metrics = {
                "brightness_avg": 0,
                "contrast_avg": 0,
                "blur_score": 0,
                "noise_level": 0,
                "overall_quality": "good"
            }
            
            frame_count = 0
            brightness_sum = 0
            contrast_sum = 0
            blur_sum = 0
            
            # Sample frames for quality analysis
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            sample_rate = max(1, total_frames // 20)  # Sample ~20 frames
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                if frame_count % sample_rate == 0:
                    # Convert to grayscale
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    
                    # Brightness (mean intensity)
                    brightness = np.mean(gray)
                    brightness_sum += brightness
                    
                    # Contrast (standard deviation)
                    contrast = np.std(gray)
                    contrast_sum += contrast
                    
                    # Blur detection (Laplacian variance)
                    blur = cv2.Laplacian(gray, cv2.CV_64F).var()
                    blur_sum += blur
                
                frame_count += 1
            
            cap.release()
            
            # Calculate averages
            if frame_count > 0:
                samples = frame_count // sample_rate + 1
                quality_metrics["brightness_avg"] = brightness_sum / samples
                quality_metrics["contrast_avg"] = contrast_sum / samples
                quality_metrics["blur_score"] = blur_sum / samples
                
                # Determine overall quality
                if quality_metrics["blur_score"] < 100:
                    quality_metrics["overall_quality"] = "poor"
                elif quality_metrics["blur_score"] < 500:
                    quality_metrics["overall_quality"] = "fair"
                else:
                    quality_metrics["overall_quality"] = "good"
            
            return quality_metrics
            
        except Exception as e:
            print(f"Error analyzing video quality: {str(e)}")
            return {"overall_quality": "unknown"}
    
    async def process_video(self, file_path: str, session_id: str) -> VideoAnalysisResult:
        """
        Main video processing pipeline
        """
        try:
            print(f"Starting video processing for session {session_id}")
            
            # Validate video
            is_valid, error_msg = await self.validate_video(file_path)
            if not is_valid:
                raise ValueError(f"Video validation failed: {error_msg}")
            
            # Extract metadata
            metadata = await self.extract_video_metadata(file_path)
            duration = metadata.get("duration", 0)
            
            # Extract key frames
            key_frames = await self.extract_key_frames(file_path, session_id)
            
            # Analyze video quality
            quality_metrics = await self.analyze_video_quality(file_path)
            
            # Detect scene changes
            scene_changes = self.detect_scene_changes(file_path)
            
            print(f"Video processing completed: {len(key_frames)} frames extracted, {len(scene_changes)} scene changes detected")
            
            # Create initial analysis result (AI analysis will be added later)
            result = VideoAnalysisResult(
                session_id=session_id,
                filename=os.path.basename(file_path),
                duration=duration,
                key_frames=key_frames,
                events_detected=[],  # Will be populated by AI agent
                summary="",  # Will be populated by AI agent
                guideline_adherence={"overall_score": 0, "violations": [], "adherence_points": [], "recommendations": []},
                timestamp=datetime.now().isoformat()
            )
            
            return result
            
        except Exception as e:
            print(f"Error processing video: {str(e)}")
            raise e
    
    def cleanup_session_files(self, session_id: str):
        """
        Clean up temporary files for a session
        """
        try:
            for filename in os.listdir(self.processed_dir):
                if filename.startswith(f"{session_id}_"):
                    file_path = os.path.join(self.processed_dir, filename)
                    os.remove(file_path)
            print(f"Cleaned up files for session {session_id}")
        except Exception as e:
            print(f"Error cleaning up files: {str(e)}")
    
    async def get_frame_description(self, frame_path: str) -> str:
        """
        Generate a basic description of a frame (to be enhanced by AI)
        """
        try:
            # Read frame
            frame = cv2.imread(frame_path)
            if frame is None:
                return "Unable to read frame"
            
            height, width = frame.shape[:2]
            
            # Basic analysis
            description_parts = [f"Frame dimensions: {width}x{height}"]
            
            # Color analysis
            mean_color = np.mean(frame, axis=(0, 1))
            dominant_color = "blue" if mean_color[0] > max(mean_color[1], mean_color[2]) else \
                           "green" if mean_color[1] > mean_color[2] else "red"
            description_parts.append(f"Dominant color: {dominant_color}")
            
            # Brightness
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            brightness = np.mean(gray)
            brightness_level = "bright" if brightness > 150 else "normal" if brightness > 80 else "dark"
            description_parts.append(f"Brightness: {brightness_level}")
            
            return ", ".join(description_parts)
            
        except Exception as e:
            return f"Error analyzing frame: {str(e)}" 