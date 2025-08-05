import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import {
  Box,
  Typography,
  Button,
  LinearProgress,
  Alert,
  Paper,
  Stack,
  Chip
} from '@mui/material';
import {
  CloudUpload as CloudUploadIcon,
  VideoFile as VideoFileIcon,
  CheckCircle as CheckCircleIcon
} from '@mui/icons-material';
import { VideoUploaderProps } from '../types';

const VideoUploader: React.FC<VideoUploaderProps> = ({ onVideoUpload, isProcessing }) => {
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback((acceptedFiles: File[], rejectedFiles: any[]) => {
    setError(null);
    
    if (rejectedFiles.length > 0) {
      const rejection = rejectedFiles[0];
      if (rejection.errors.some((e: any) => e.code === 'file-too-large')) {
        setError('File is too large. Maximum size is 100MB.');
      } else if (rejection.errors.some((e: any) => e.code === 'file-invalid-type')) {
        setError('Invalid file type. Please upload MP4, AVI, MOV, or MKV files.');
      } else {
        setError('File upload failed. Please try again.');
      }
      return;
    }

    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      
      // Additional validation
      if (file.size > 100 * 1024 * 1024) { // 100MB
        setError('File is too large. Maximum size is 100MB.');
        return;
      }

      setUploadedFile(file);
      setError(null);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'video/*': ['.mp4', '.avi', '.mov', '.mkv']
    },
    maxSize: 100 * 1024 * 1024, // 100MB
    multiple: false,
    disabled: isProcessing
  });

  const handleUpload = () => {
    if (uploadedFile) {
      onVideoUpload(uploadedFile);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatDuration = (file: File): Promise<string> => {
    return new Promise((resolve) => {
      const video = document.createElement('video');
      video.preload = 'metadata';
      video.onloadedmetadata = () => {
        const duration = video.duration;
        const minutes = Math.floor(duration / 60);
        const seconds = Math.floor(duration % 60);
        resolve(`${minutes}:${seconds.toString().padStart(2, '0')}`);
      };
      video.onerror = () => resolve('Unknown');
      video.src = URL.createObjectURL(file);
    });
  };

  const [videoDuration, setVideoDuration] = useState<string>('');

  React.useEffect(() => {
    if (uploadedFile) {
      formatDuration(uploadedFile).then(setVideoDuration);
    }
  }, [uploadedFile]);

  return (
    <Box>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <Paper
        {...getRootProps()}
        sx={{
          p: 4,
          border: 2,
          borderStyle: 'dashed',
          borderColor: isDragActive ? 'primary.main' : 'grey.300',
          backgroundColor: isDragActive ? 'action.hover' : 'background.default',
          cursor: isProcessing ? 'not-allowed' : 'pointer',
          transition: 'all 0.2s ease-in-out',
          opacity: isProcessing ? 0.6 : 1,
          '&:hover': {
            borderColor: isProcessing ? 'grey.300' : 'primary.main',
            backgroundColor: isProcessing ? 'background.default' : 'action.hover',
          }
        }}
      >
        <input {...getInputProps()} />
        
        <Stack spacing={2} alignItems="center">
          <CloudUploadIcon 
            sx={{ 
              fontSize: 64, 
              color: isDragActive ? 'primary.main' : 'grey.400' 
            }} 
          />
          
          <Typography variant="h6" textAlign="center">
            {isDragActive
              ? 'Drop the video file here'
              : 'Drag & drop a video file here, or click to select'
            }
          </Typography>
          
          <Typography variant="body2" color="text.secondary" textAlign="center">
            Supported formats: MP4, AVI, MOV, MKV (Max: 100MB, 2 minutes)
          </Typography>

          {uploadedFile && (
            <Box sx={{ mt: 2, width: '100%' }}>
              <Paper elevation={1} sx={{ p: 2, bgcolor: 'grey.50' }}>
                <Stack direction="row" spacing={2} alignItems="center">
                  <VideoFileIcon color="primary" />
                  <Box sx={{ flexGrow: 1 }}>
                    <Typography variant="subtitle2" noWrap>
                      {uploadedFile.name}
                    </Typography>
                    <Stack direction="row" spacing={1} sx={{ mt: 0.5 }}>
                      <Chip label={formatFileSize(uploadedFile.size)} size="small" />
                      {videoDuration && (
                        <Chip label={`Duration: ${videoDuration}`} size="small" />
                      )}
                    </Stack>
                  </Box>
                  <CheckCircleIcon color="success" />
                </Stack>
              </Paper>
            </Box>
          )}
        </Stack>
      </Paper>

      {uploadedFile && (
        <Box sx={{ mt: 2, textAlign: 'center' }}>
          <Button
            variant="contained"
            size="large"
            onClick={handleUpload}
            disabled={isProcessing}
            startIcon={<CloudUploadIcon />}
            sx={{ minWidth: 200 }}
          >
            {isProcessing ? 'Processing...' : 'Upload & Analyze Video'}
          </Button>
        </Box>
      )}

      {isProcessing && (
        <Box sx={{ mt: 2 }}>
          <Typography variant="body2" gutterBottom textAlign="center">
            Processing video... This may take a few moments.
          </Typography>
          <LinearProgress />
        </Box>
      )}
    </Box>
  );
};

export default VideoUploader; 