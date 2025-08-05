// Type definitions for the Visual Understanding Chat Assistant Frontend

export interface VideoEvent {
  event_type: string;
  timestamp: number;
  confidence: number;
  description: string;
  guideline_violation: boolean;
}

export interface VideoFrame {
  frame_number: number;
  timestamp: number;
  frame_path: string;
  description?: string;
}

export interface GuidelineAdherence {
  overall_score: number;
  violations: VideoEvent[];
  adherence_points: VideoEvent[];
  recommendations: string[];
}

export interface VideoAnalysisResult {
  session_id: string;
  filename: string;
  duration: number;
  key_frames: VideoFrame[];
  events_detected: VideoEvent[];
  summary: string;
  guideline_adherence: GuidelineAdherence;
  timestamp: string;
}

export interface ChatMessage {
  content: string;
  timestamp?: string;
  session_id?: string;
}

export interface ConversationResponse {
  content: string;
  timestamp: string;
  session_id: string;
  context_used?: boolean;
}

export interface ConversationTurn {
  session_id: string;
  user_message: string;
  ai_response: string;
  timestamp: string;
  context_length?: number;
}

export interface ChatInterfaceProps {
  sessionId: string;
  videoAnalysis: VideoAnalysisResult | null;
}

export interface VideoUploaderProps {
  onVideoUpload: (file: File) => void;
  isProcessing: boolean;
}

export interface VideoAnalysisDisplayProps {
  analysis: VideoAnalysisResult | null;
  isProcessing: boolean;
}

export interface MessageDisplayProps {
  message: string;
  isUser: boolean;
  timestamp: string;
}

// WebSocket message types
export interface WebSocketMessage {
  type: 'message' | 'response' | 'error' | 'status';
  content: string;
  timestamp: string;
  session_id?: string;
}

// API response types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export interface UploadProgress {
  loaded: number;
  total: number;
  percentage: number;
}

// UI State types
export interface ChatState {
  messages: Array<{
    content: string;
    isUser: boolean;
    timestamp: string;
  }>;
  isLoading: boolean;
  error: string | null;
}

export interface AppState {
  sessionId: string;
  videoAnalysis: VideoAnalysisResult | null;
  isVideoProcessing: boolean;
  chatState: ChatState;
} 