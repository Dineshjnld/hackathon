#!/usr/bin/env python3
"""
Demo script for Visual Understanding Chat Assistant
Tests the core functionality of the API
"""

import asyncio
import aiohttp
import json
import os
import time
from pathlib import Path

# Configuration
API_BASE_URL = "http://localhost:8000"
DEMO_SESSION_ID = f"demo_session_{int(time.time())}"

class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_colored(text, color):
    """Print colored text to terminal"""
    print(f"{color}{text}{Colors.ENDC}")

def print_banner():
    """Print demo banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║              Visual Understanding Chat Assistant             ║
    ║                        API Demo Script                      ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print_colored(banner, Colors.HEADER)

async def check_api_health(session):
    """Check if the API is running"""
    try:
        async with session.get(f"{API_BASE_URL}/health") as response:
            if response.status == 200:
                data = await response.json()
                print_colored("✅ API Health Check: PASSED", Colors.OKGREEN)
                print(f"   Status: {data.get('status', 'unknown')}")
                return True
            else:
                print_colored(f"❌ API Health Check: FAILED (Status: {response.status})", Colors.FAIL)
                return False
    except Exception as e:
        print_colored(f"❌ API Health Check: FAILED ({str(e)})", Colors.FAIL)
        return False

async def test_api_info(session):
    """Test the root API endpoint"""
    try:
        async with session.get(f"{API_BASE_URL}/") as response:
            if response.status == 200:
                data = await response.json()
                print_colored("✅ API Info: SUCCESS", Colors.OKGREEN)
                print(f"   Version: {data.get('version', 'unknown')}")
                print(f"   Message: {data.get('message', 'unknown')}")
                return True
            else:
                print_colored(f"❌ API Info: FAILED (Status: {response.status})", Colors.FAIL)
                return False
    except Exception as e:
        print_colored(f"❌ API Info: FAILED ({str(e)})", Colors.FAIL)
        return False

async def create_demo_video():
    """Create a simple demo video file for testing"""
    try:
        import cv2
        import numpy as np
        
        # Create a simple video with colored frames
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter('demo_video.mp4', fourcc, 30.0, (640, 480))
        
        for i in range(300):  # 10 seconds at 30fps
            # Create different colored frames
            if i < 100:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                frame[:, :] = (0, 255, 0)  # Green
            elif i < 200:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                frame[:, :] = (0, 0, 255)  # Red
            else:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                frame[:, :] = (255, 0, 0)  # Blue
            
            # Add some text
            cv2.putText(frame, f'Frame {i}', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(frame, 'Demo Video', (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            out.write(frame)
        
        out.release()
        print_colored("✅ Demo video created: demo_video.mp4", Colors.OKGREEN)
        return True
        
    except ImportError:
        print_colored("⚠️  OpenCV not available, skipping video creation", Colors.WARNING)
        return False
    except Exception as e:
        print_colored(f"❌ Failed to create demo video: {str(e)}", Colors.FAIL)
        return False

async def test_video_upload(session):
    """Test video upload functionality"""
    if not os.path.exists('demo_video.mp4'):
        print_colored("⚠️  No demo video found, skipping upload test", Colors.WARNING)
        return False
    
    try:
        data = aiohttp.FormData()
        data.add_field('file', open('demo_video.mp4', 'rb'), filename='demo_video.mp4', content_type='video/mp4')
        data.add_field('session_id', DEMO_SESSION_ID)
        
        print_colored("📤 Uploading demo video...", Colors.OKBLUE)
        
        async with session.post(f"{API_BASE_URL}/upload-video/", data=data) as response:
            if response.status == 200:
                result = await response.json()
                print_colored("✅ Video Upload: SUCCESS", Colors.OKGREEN)
                print(f"   Filename: {result.get('filename', 'unknown')}")
                print(f"   Duration: {result.get('duration', 0):.1f}s")
                print(f"   Events detected: {len(result.get('events_detected', []))}")
                print(f"   Summary length: {len(result.get('summary', ''))}")
                return result
            else:
                error_text = await response.text()
                print_colored(f"❌ Video Upload: FAILED (Status: {response.status})", Colors.FAIL)
                print(f"   Error: {error_text}")
                return False
                
    except Exception as e:
        print_colored(f"❌ Video Upload: FAILED ({str(e)})", Colors.FAIL)
        return False

async def test_chat_functionality(session, video_analysis=None):
    """Test chat functionality"""
    test_messages = [
        "Hello! Can you tell me about the video I uploaded?",
        "What events were detected?",
        "Can you provide a summary?",
        "Thank you for the analysis!"
    ]
    
    for i, message in enumerate(test_messages, 1):
        try:
            print_colored(f"💬 Testing chat message {i}/4: '{message}'", Colors.OKBLUE)
            
            payload = {
                "content": message,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "session_id": DEMO_SESSION_ID
            }
            
            async with session.post(
                f"{API_BASE_URL}/chat/{DEMO_SESSION_ID}",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    print_colored(f"✅ Chat Message {i}: SUCCESS", Colors.OKGREEN)
                    print(f"   Response length: {len(result.get('content', ''))}")
                    print(f"   Context used: {result.get('context_used', False)}")
                    
                    # Show first 100 characters of response
                    response_preview = result.get('content', '')[:100]
                    if len(result.get('content', '')) > 100:
                        response_preview += "..."
                    print(f"   Preview: {response_preview}")
                    
                else:
                    error_text = await response.text()
                    print_colored(f"❌ Chat Message {i}: FAILED (Status: {response.status})", Colors.FAIL)
                    print(f"   Error: {error_text}")
                    
        except Exception as e:
            print_colored(f"❌ Chat Message {i}: FAILED ({str(e)})", Colors.FAIL)
        
        # Small delay between messages
        await asyncio.sleep(1)

async def test_conversation_history(session):
    """Test conversation history retrieval"""
    try:
        async with session.get(f"{API_BASE_URL}/conversation/{DEMO_SESSION_ID}") as response:
            if response.status == 200:
                result = await response.json()
                history = result.get('history', [])
                print_colored("✅ Conversation History: SUCCESS", Colors.OKGREEN)
                print(f"   Number of turns: {len(history)}")
                return True
            else:
                error_text = await response.text()
                print_colored(f"❌ Conversation History: FAILED (Status: {response.status})", Colors.FAIL)
                print(f"   Error: {error_text}")
                return False
                
    except Exception as e:
        print_colored(f"❌ Conversation History: FAILED ({str(e)})", Colors.FAIL)
        return False

async def cleanup_demo_files():
    """Clean up demo files"""
    try:
        if os.path.exists('demo_video.mp4'):
            os.remove('demo_video.mp4')
            print_colored("🧹 Cleaned up demo video file", Colors.OKCYAN)
    except Exception as e:
        print_colored(f"⚠️  Failed to clean up files: {str(e)}", Colors.WARNING)

async def main():
    """Main demo function"""
    print_banner()
    
    # Check if API is accessible
    print_colored("🔍 Testing API connectivity...", Colors.OKBLUE)
    
    timeout = aiohttp.ClientTimeout(total=60)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        
        # Test 1: Health check
        if not await check_api_health(session):
            print_colored("\n❌ API is not accessible. Please start the backend server first.", Colors.FAIL)
            print("   Run: python -m uvicorn backend.main:app --reload")
            return
        
        # Test 2: API info
        await test_api_info(session)
        
        print_colored("\n📹 Video Processing Tests", Colors.HEADER)
        
        # Test 3: Create demo video
        video_created = await create_demo_video()
        
        # Test 4: Video upload (if video was created)
        video_analysis = None
        if video_created:
            video_analysis = await test_video_upload(session)
        
        print_colored("\n💬 Chat Functionality Tests", Colors.HEADER)
        
        # Test 5: Chat functionality
        await test_chat_functionality(session, video_analysis)
        
        # Test 6: Conversation history
        await test_conversation_history(session)
        
    # Cleanup
    print_colored("\n🧹 Cleanup", Colors.HEADER)
    await cleanup_demo_files()
    
    print_colored("\n🎉 Demo completed!", Colors.OKGREEN)
    print_colored("Check the results above to see which tests passed/failed.", Colors.OKCYAN)

if __name__ == "__main__":
    asyncio.run(main()) 