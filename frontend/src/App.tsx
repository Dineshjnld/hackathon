import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  AppBar,
  Toolbar,
  ThemeProvider,
  createTheme,
  CssBaseline
} from '@mui/material';
import VideoUploader from './components/VideoUploader';
import ChatInterface from './components/ChatInterface';
import VideoAnalysisDisplay from './components/VideoAnalysisDisplay';
import { VideoAnalysisResult } from './types';
import './App.css';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#f5f5f5',
    },
  },
  typography: {
    h4: {
      fontWeight: 600,
    },
    h6: {
      fontWeight: 500,
    },
  },
});

function App() {
  const [sessionId] = useState<string>(() => 
    `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
  );
  const [videoAnalysis, setVideoAnalysis] = useState<VideoAnalysisResult | null>(null);
  const [isVideoProcessing, setIsVideoProcessing] = useState<boolean>(false);

  const handleVideoUpload = async (file: File) => {
    setIsVideoProcessing(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('session_id', sessionId);

      const response = await fetch('/upload-video/', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Upload failed: ${response.statusText}`);
      }

      const analysis = await response.json();
      setVideoAnalysis(analysis);
    } catch (error) {
      console.error('Error uploading video:', error);
      alert('Failed to upload and process video. Please try again.');
    } finally {
      setIsVideoProcessing(false);
    }
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ flexGrow: 1, minHeight: '100vh', bgcolor: 'background.default' }}>
        <AppBar position="static" elevation={1}>
          <Toolbar>
            <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
              Visual Understanding Chat Assistant
            </Typography>
            <Typography variant="body2" sx={{ opacity: 0.8 }}>
              Session: {sessionId.split('_')[1]}
            </Typography>
          </Toolbar>
        </AppBar>

        <Container maxWidth="xl" sx={{ mt: 3, mb: 3 }}>
          <Grid container spacing={3}>
            {/* Video Upload Section */}
            <Grid item xs={12}>
              <Paper elevation={2} sx={{ p: 3 }}>
                <Typography variant="h5" gutterBottom>
                  Video Upload & Processing
                </Typography>
                <VideoUploader
                  onVideoUpload={handleVideoUpload}
                  isProcessing={isVideoProcessing}
                />
              </Paper>
            </Grid>

            {/* Main Content Area */}
            <Grid item xs={12} lg={8}>
              <Paper elevation={2} sx={{ p: 3, height: 600 }}>
                <Typography variant="h5" gutterBottom>
                  AI Chat Assistant
                </Typography>
                <ChatInterface
                  sessionId={sessionId}
                  videoAnalysis={videoAnalysis}
                />
              </Paper>
            </Grid>

            {/* Video Analysis Sidebar */}
            <Grid item xs={12} lg={4}>
              <Paper elevation={2} sx={{ p: 3, height: 600 }}>
                <Typography variant="h5" gutterBottom>
                  Video Analysis
                </Typography>
                <VideoAnalysisDisplay
                  analysis={videoAnalysis}
                  isProcessing={isVideoProcessing}
                />
              </Paper>
            </Grid>
          </Grid>

          {/* Info Section */}
          <Box mt={4}>
            <Paper elevation={1} sx={{ p: 3, bgcolor: 'primary.main', color: 'white' }}>
              <Typography variant="h6" gutterBottom>
                How to Use
              </Typography>
              <Typography variant="body1">
                1. Upload a video file (max 2 minutes, supported formats: MP4, AVI, MOV, MKV)
                <br />
                2. Wait for AI analysis to complete
                <br />
                3. Ask questions about the video content, events, or guideline adherence
                <br />
                4. Get detailed responses with specific timestamps and insights
              </Typography>
            </Paper>
          </Box>
        </Container>
      </Box>
    </ThemeProvider>
  );
}

export default App; 