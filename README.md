# Visual Understanding Chat Assistant

A sophisticated AI-powered system for video analysis and conversational understanding, built for the MantraHackathon Round 1 challenge.

## 🎯 Project Overview

The Visual Understanding Chat Assistant is an agentic AI system that processes video content, identifies events, analyzes guideline adherence, and engages in multi-turn conversations about the analyzed content. The system combines computer vision, natural language processing, and conversational AI to provide comprehensive video understanding capabilities.

### Key Features

- **🎥 Video Processing**: Supports videos up to 2 minutes with automatic frame extraction and quality analysis
- **🤖 AI-Powered Analysis**: Uses GPT-4V for visual understanding and event detection
- **💬 Multi-Turn Conversations**: Context-aware chat with conversation memory
- **📊 Guideline Adherence**: Automatic detection of compliance and violations
- **⚡ Real-Time Interface**: Modern React frontend with Material-UI components
- **🔄 Agentic Workflow**: Intelligent decision-making and response generation

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Frontend (React + TypeScript)"
        A[Video Upload Interface]
        B[Chat Interface]
        C[Analysis Display]
        D[Real-time Updates]
    end
    
    subgraph "Backend (FastAPI)"
        E[API Gateway]
        F[Video Processor]
        G[AI Agent]
        H[Conversation Manager]
    end
    
    subgraph "AI Services"
        I[GPT-4V Vision]
        J[GPT-4 Chat]
        K[OpenCV Processing]
    end
    
    subgraph "Storage"
        L[SQLite Database]
        M[File System]
        N[Session Cache]
    end
    
    A --> E
    B --> E
    C --> E
    E --> F
    E --> G
    E --> H
    F --> K
    F --> M
    G --> I
    G --> J
    H --> L
    H --> N
    
    style A fill:#e1f5fe
    style B fill:#e1f5fe
    style C fill:#e1f5fe
    style F fill:#f3e5f5
    style G fill:#f3e5f5
    style H fill:#f3e5f5
    style I fill:#fff3e0
    style J fill:#fff3e0
```

### Component Breakdown

#### Frontend Components
- **Video Uploader**: Drag-and-drop interface with file validation
- **Chat Interface**: Real-time messaging with markdown support
- **Analysis Display**: Interactive results with expandable sections
- **Type System**: Full TypeScript support for type safety

#### Backend Services
- **FastAPI Application**: RESTful APIs and WebSocket support
- **Video Processor**: Frame extraction, quality analysis, scene detection
- **AI Agent**: GPT-4V integration for visual analysis and conversation
- **Conversation Manager**: Session management and context persistence

#### Data Flow
1. **Video Upload** → Validation → Frame Extraction → AI Analysis
2. **Chat Request** → Context Retrieval → AI Processing → Response Generation
3. **Analysis Results** → Database Storage → Frontend Display

## 🛠️ Tech Stack Justification

### Backend Technologies

**FastAPI** - Chosen for its:
- Excellent async support for AI API calls
- Automatic API documentation with OpenAPI
- Built-in data validation with Pydantic
- High performance for concurrent requests
- WebSocket support for real-time chat

**OpenCV** - Selected for:
- Comprehensive video processing capabilities
- Efficient frame extraction and analysis
- Industry-standard computer vision tools
- Python integration and performance

**SQLite + SQLAlchemy** - Ideal for:
- Lightweight deployment and development
- ACID compliance for conversation data
- Easy migration to PostgreSQL for production
- Async support with aiosqlite

### AI/ML Models

**GPT-4V (Vision)** - Primary choice for:
- State-of-the-art visual understanding
- Detailed scene analysis and object detection
- Natural language description generation
- Guideline adherence assessment

**GPT-4** - Used for:
- Conversational responses
- Context-aware dialogue management
- Summary generation and analysis

### Frontend Technologies

**React + TypeScript** - Provides:
- Component-based architecture
- Strong typing for better development
- Excellent ecosystem and community support
- Modern development tools and patterns

**Material-UI** - Offers:
- Professional, accessible design system
- Comprehensive component library
- Responsive design out of the box
- Consistent user experience

## 📋 Prerequisites

- **Python 3.8+** - Backend runtime
- **Node.js 16+** - Frontend development
- **OpenAI API Key** - For AI services
- **Git** - Version control

## 🚀 Setup and Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd visual-understanding-chat-assistant
```

### 2. Backend Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp env.example .env
# Edit .env with your OpenAI API key

# Initialize database
python -c "from backend.conversation_manager import ConversationManager; import asyncio; asyncio.run(ConversationManager().initialize_database())"
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

### 4. Environment Configuration

Create a `.env` file in the project root:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Application Configuration
APP_ENV=development
DEBUG=true

# Database Configuration
DATABASE_URL=sqlite:///./conversations.db

# Video Processing Configuration
MAX_VIDEO_DURATION=120
MAX_FILE_SIZE=104857600
UPLOAD_DIRECTORY=uploads
PROCESSED_DIRECTORY=processed

# AI Configuration
AI_MODEL=gpt-4-vision-preview
AI_MAX_TOKENS=1000
AI_TEMPERATURE=0.7
CONTEXT_WINDOW=10

# Server Configuration
HOST=0.0.0.0
PORT=8000
RELOAD=true
```

## 🎮 Usage Instructions

### Starting the Application

1. **Start the Backend Server**:
```bash
# From project root
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

2. **Start the Frontend Development Server**:
```bash
# From frontend directory
cd frontend
npm start
```

3. **Access the Application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Using the Chat Assistant

#### 1. Video Upload
- Drag and drop a video file or click to select
- Supported formats: MP4, AVI, MOV, MKV
- Maximum duration: 2 minutes
- Maximum file size: 100MB

#### 2. Video Analysis
The system automatically:
- Extracts key frames at 1fps intervals
- Analyzes each frame using GPT-4V
- Detects events and objects
- Assesses guideline adherence
- Generates comprehensive summary

#### 3. Multi-Turn Conversation
Ask questions like:
- "What events were detected in the video?"
- "Were there any safety violations?"
- "Can you explain what happened at timestamp 1:23?"
- "What are your recommendations for improvement?"

#### 4. Analysis Results
View detailed results including:
- **Summary**: Overall video content description
- **Events**: Timestamped event detection with confidence scores
- **Guideline Adherence**: Compliance analysis with violations and recommendations
- **Interactive Timeline**: Navigate through detected events

### Example Conversation Flow

```
User: "What did you find in this traffic video?"

AI: "I analyzed your traffic video and detected several key events:

🚗 **Vehicle Movement Events** (3 detected)
- Normal vehicle flow at timestamps 0:15, 0:45, 1:20

⚠️ **Traffic Violations** (1 detected)  
- Vehicle ran red light at timestamp 0:38 (confidence: 85%)

🚶 **Pedestrian Activity** (2 detected)
- Safe crosswalk usage at 0:52
- Jaywalking incident at 1:05 (violation)

**Guideline Adherence Score: 65%**
The video shows mixed compliance with traffic safety guidelines."

User: "Tell me more about the red light violation at 0:38"

AI: "At timestamp 0:38, I detected a sedan vehicle entering the intersection approximately 2 seconds after the traffic light turned red. The vehicle was traveling at what appears to be normal speed, suggesting the driver may not have noticed the signal change. This represents a clear traffic violation that could result in accidents or citations.

Recommendations:
- Review traffic signal timing at this intersection
- Consider additional warning signals for approaching vehicles
- Monitor this location for repeat violations"

User: "What safety recommendations do you have?"

AI: "Based on my analysis, here are key safety recommendations:

1. **Traffic Signal Improvements**
   - Install countdown timers for drivers
   - Extend yellow light duration if needed

2. **Pedestrian Safety**
   - Add more visible crosswalk markings
   - Install pedestrian crossing signals

3. **Monitoring & Enforcement**
   - Increase surveillance at this intersection
   - Consider automated traffic enforcement

4. **Infrastructure**
   - Review sight lines and visibility
   - Ensure proper street lighting

The overall adherence score of 65% indicates moderate compliance with room for improvement."
```

## 📡 API Endpoints

### Core Endpoints

#### Video Upload and Analysis
```http
POST /upload-video/
Content-Type: multipart/form-data

Parameters:
- file: Video file (required)
- session_id: Session identifier (optional)

Response: VideoAnalysisResult
```

#### Chat with AI Assistant
```http
POST /chat/{session_id}
Content-Type: application/json

Body:
{
  "content": "Your message here",
  "timestamp": "2024-01-01T12:00:00Z",
  "session_id": "session_123"
}

Response: ConversationResponse
```

#### WebSocket Chat
```http
WS /ws/{session_id}

Send:
{
  "type": "message",
  "content": "Your message",
  "timestamp": "2024-01-01T12:00:00Z"
}

Receive:
{
  "type": "response",
  "content": "AI response",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

#### Conversation History
```http
GET /conversation/{session_id}

Response:
{
  "session_id": "session_123",
  "history": [ConversationTurn...]
}
```

### Utility Endpoints

```http
GET /health                    # Health check
GET /                         # API information
DELETE /conversation/{session_id}  # Clear conversation
```

## 🧪 Testing

### Backend Testing
```bash
# Run tests (when implemented)
pytest backend/tests/

# Test API endpoints
curl -X GET http://localhost:8000/health

# Test video upload
curl -X POST -F "file=@test_video.mp4" http://localhost:8000/upload-video/
```

### Frontend Testing
```bash
cd frontend
npm test
```

### Integration Testing
1. Start both backend and frontend
2. Upload a test video
3. Verify analysis results
4. Test chat functionality
5. Check conversation persistence

## 🐛 Troubleshooting

### Common Issues

#### Backend Issues

**Issue**: `ModuleNotFoundError: No module named 'backend'`
```bash
# Solution: Run from project root
python -m uvicorn backend.main:app --reload
```

**Issue**: `OpenAI API key not found`
```bash
# Solution: Check .env file
echo $OPENAI_API_KEY  # Should output your key
```

**Issue**: `Database initialization error`
```bash
# Solution: Recreate database
rm conversations.db
python -c "from backend.conversation_manager import ConversationManager; import asyncio; asyncio.run(ConversationManager().initialize_database())"
```

#### Frontend Issues

**Issue**: `Module not found: Can't resolve './components/...'`
```bash
# Solution: Ensure all components are created
ls frontend/src/components/
```

**Issue**: `Network Error when uploading video`
```bash
# Solution: Check backend is running
curl http://localhost:8000/health
```

#### AI/Video Processing Issues

**Issue**: `GPT-4V rate limit exceeded`
- Wait for rate limit reset
- Reduce concurrent requests
- Consider using GPT-4V alternative

**Issue**: `OpenCV video processing fails`
```bash
# Solution: Install additional codecs
pip install opencv-python-headless
```

**Issue**: `Video file not supported`
- Check file format (MP4, AVI, MOV, MKV only)
- Verify file size (< 100MB)
- Ensure duration (< 2 minutes)

### Debug Mode

Enable debug logging:
```bash
# Backend
export DEBUG=true
python -m uvicorn backend.main:app --reload --log-level debug

# Frontend
cd frontend
REACT_APP_DEBUG=true npm start
```

## 🚀 Deployment

### Production Deployment

#### Backend (Docker)
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ ./backend/
COPY .env .

EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Frontend (Production Build)
```bash
cd frontend
npm run build

# Serve with nginx or serve
npx serve -s build -l 3000
```

#### Environment Variables for Production
```env
# Production settings
APP_ENV=production
DEBUG=false
DATABASE_URL=postgresql://user:pass@localhost/db
OPENAI_API_KEY=your_production_key

# Security settings
CORS_ORIGINS=["https://yourdomain.com"]
```

### Scaling Considerations

1. **Database**: Migrate to PostgreSQL for production
2. **File Storage**: Use cloud storage (AWS S3, Google Cloud Storage)
3. **AI Rate Limits**: Implement request queuing and retry logic
4. **Video Processing**: Use background tasks with Celery/Redis
5. **Caching**: Add Redis for session and response caching

## 🎯 Future Enhancements

### Planned Features
- [ ] **Batch Video Processing**: Process multiple videos simultaneously
- [ ] **Advanced Analytics**: Detailed statistics and reporting
- [ ] **Custom Guidelines**: User-defined compliance rules
- [ ] **Export Functionality**: PDF reports and data export
- [ ] **Video Annotation**: Interactive timeline with annotations
- [ ] **Mobile App**: React Native mobile application
- [ ] **Live Streaming**: Real-time video stream analysis
- [ ] **Multi-language Support**: Internationalization

### Technical Improvements
- [ ] **Performance Optimization**: Caching and async improvements
- [ ] **Model Fine-tuning**: Custom computer vision models
- [ ] **Advanced NLP**: Sentiment analysis and entity extraction
- [ ] **Real-time Collaboration**: Multi-user sessions
- [ ] **API Versioning**: Backward compatibility support
- [ ] **Comprehensive Testing**: Unit, integration, and E2E tests

## 🤝 Contributing

We welcome contributions! Please follow these guidelines:

### Development Workflow
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Standards
- **Python**: Follow PEP 8, use type hints
- **TypeScript**: Follow ESLint rules, maintain type safety
- **Documentation**: Update README and inline comments
- **Testing**: Add tests for new features

### Pull Request Process
1. Ensure all tests pass
2. Update documentation as needed
3. Add description of changes
4. Request review from maintainers

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Team

**Visual Understanding Chat Assistant Team**
- Architecture & Backend Development
- Frontend & UI/UX Design  
- AI Integration & Optimization
- Documentation & Testing

## 🙏 Acknowledgments

- **OpenAI** for GPT-4V and GPT-4 APIs
- **Material-UI** for the excellent React component library
- **FastAPI** for the high-performance web framework
- **OpenCV** for computer vision capabilities
- **MantraHackathon** for the opportunity to build this system

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the API documentation at `/docs`

---

**Built with ❤️ for MantraHackathon Round 1**

*Demonstrating the power of AI-driven visual understanding and conversational interfaces*
``` 