import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  TextField,
  Button,
  Typography,
  Paper,
  Stack,
  CircularProgress,
  Alert,
  Divider,
  Chip
} from '@mui/material';
import {
  Send as SendIcon,
  Smart as SmartIcon,
  Person as PersonIcon
} from '@mui/icons-material';
import ReactMarkdown from 'react-markdown';
import { ChatInterfaceProps, ConversationResponse } from '../types';

interface Message {
  content: string;
  isUser: boolean;
  timestamp: string;
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ sessionId, videoAnalysis }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [currentMessage, setCurrentMessage] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Add initial message when video analysis is available
    if (videoAnalysis && messages.length === 0) {
      const initialMessage: Message = {
        content: `Hello! I've analyzed your video "${videoAnalysis.filename}" (${videoAnalysis.duration.toFixed(1)}s). I detected ${videoAnalysis.events_detected.length} events and generated a comprehensive summary. Feel free to ask me any questions about the video content, events, or guideline adherence!`,
        isUser: false,
        timestamp: new Date().toISOString()
      };
      setMessages([initialMessage]);
    }
  }, [videoAnalysis, messages.length]);

  const sendMessage = async () => {
    if (!currentMessage.trim() || isLoading) return;

    const userMessage: Message = {
      content: currentMessage,
      isUser: true,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setCurrentMessage('');
    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch(`/chat/${sessionId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content: currentMessage,
          timestamp: userMessage.timestamp,
          session_id: sessionId
        }),
      });

      if (!response.ok) {
        throw new Error(`Chat request failed: ${response.statusText}`);
      }

      const aiResponse: ConversationResponse = await response.json();

      const aiMessage: Message = {
        content: aiResponse.content,
        isUser: false,
        timestamp: aiResponse.timestamp
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (err) {
      setError('Failed to send message. Please try again.');
      console.error('Chat error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (event: React.KeyboardEvent) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  const suggestedQuestions = [
    "What events were detected in the video?",
    "Were there any guideline violations?",
    "Can you summarize the key findings?",
    "What happens at timestamp 30 seconds?",
    "What recommendations do you have?"
  ];

  const handleSuggestedQuestion = (question: string) => {
    setCurrentMessage(question);
  };

  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {/* Messages Container */}
      <Box
        sx={{
          flexGrow: 1,
          overflow: 'auto',
          p: 1,
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 1,
          bgcolor: 'background.default',
          mb: 2
        }}
      >
        {messages.length === 0 && !videoAnalysis && (
          <Box sx={{ textAlign: 'center', mt: 4, color: 'text.secondary' }}>
            <SmartIcon sx={{ fontSize: 48, mb: 2 }} />
            <Typography variant="h6" gutterBottom>
              AI Chat Assistant
            </Typography>
            <Typography variant="body2">
              Upload a video to start analyzing and chatting about the content
            </Typography>
          </Box>
        )}

        {messages.map((message, index) => (
          <Box key={index} sx={{ mb: 2 }}>
            <Stack
              direction="row"
              spacing={1}
              alignItems="flex-start"
              justifyContent={message.isUser ? 'flex-end' : 'flex-start'}
            >
              {!message.isUser && (
                <SmartIcon color="primary" sx={{ mt: 0.5 }} />
              )}

              <Paper
                elevation={1}
                sx={{
                  p: 2,
                  maxWidth: '80%',
                  bgcolor: message.isUser ? 'primary.main' : 'background.paper',
                  color: message.isUser ? 'primary.contrastText' : 'text.primary',
                }}
              >
                <Box>
                  {message.isUser ? (
                    <Typography variant="body1">{message.content}</Typography>
                  ) : (
                    <ReactMarkdown>{message.content}</ReactMarkdown>
                  )}
                  <Typography
                    variant="caption"
                    sx={{
                      display: 'block',
                      mt: 1,
                      opacity: 0.8,
                      textAlign: message.isUser ? 'right' : 'left'
                    }}
                  >
                    {formatTimestamp(message.timestamp)}
                  </Typography>
                </Box>
              </Paper>

              {message.isUser && (
                <PersonIcon color="action" sx={{ mt: 0.5 }} />
              )}
            </Stack>
          </Box>
        ))}

        {isLoading && (
          <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
            <SmartIcon color="primary" />
            <Paper elevation={1} sx={{ p: 2 }}>
              <Stack direction="row" spacing={1} alignItems="center">
                <CircularProgress size={16} />
                <Typography variant="body2">AI is thinking...</Typography>
              </Stack>
            </Paper>
          </Stack>
        )}

        <div ref={messagesEndRef} />
      </Box>

      {/* Suggested Questions */}
      {videoAnalysis && messages.length <= 1 && (
        <Box sx={{ mb: 2 }}>
          <Typography variant="body2" color="text.secondary" gutterBottom>
            Suggested questions:
          </Typography>
          <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
            {suggestedQuestions.map((question, index) => (
              <Chip
                key={index}
                label={question}
                variant="outlined"
                size="small"
                onClick={() => handleSuggestedQuestion(question)}
                sx={{ cursor: 'pointer', mb: 1 }}
              />
            ))}
          </Stack>
          <Divider sx={{ mt: 1 }} />
        </Box>
      )}

      {/* Input Area */}
      <Stack direction="row" spacing={1} alignItems="flex-end">
        <TextField
          fullWidth
          multiline
          maxRows={4}
          variant="outlined"
          placeholder="Ask me about the video content, events, or guidelines..."
          value={currentMessage}
          onChange={(e) => setCurrentMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          disabled={isLoading}
        />
        <Button
          variant="contained"
          onClick={sendMessage}
          disabled={!currentMessage.trim() || isLoading}
          sx={{ minWidth: 100, height: 56 }}
          startIcon={isLoading ? <CircularProgress size={16} /> : <SendIcon />}
        >
          {isLoading ? 'Sending' : 'Send'}
        </Button>
      </Stack>
    </Box>
  );
};

export default ChatInterface; 