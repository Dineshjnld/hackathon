import React, { useState } from 'react';
import {
  Box,
  Typography,
  Paper,
  Chip,
  Stack,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  LinearProgress,
  Alert,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  CircularProgress
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Event as EventIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Timeline as TimelineIcon,
  Assessment as AssessmentIcon,
  Videocam as VideocamIcon
} from '@mui/icons-material';
import { VideoAnalysisDisplayProps, VideoEvent } from '../types';

const VideoAnalysisDisplay: React.FC<VideoAnalysisDisplayProps> = ({ 
  analysis, 
  isProcessing 
}) => {
  const [expandedPanel, setExpandedPanel] = useState<string | false>('summary');

  const handleAccordionChange = (panel: string) => (
    event: React.SyntheticEvent,
    isExpanded: boolean
  ) => {
    setExpandedPanel(isExpanded ? panel : false);
  };

  const formatTimestamp = (seconds: number) => {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  };

  const getEventIcon = (event: VideoEvent) => {
    if (event.guideline_violation) {
      return <WarningIcon color="error" />;
    }
    return <CheckCircleIcon color="success" />;
  };

  const getEventColor = (event: VideoEvent) => {
    if (event.guideline_violation) {
      return 'error';
    }
    return 'success';
  };

  const getAdherenceColor = (score: number) => {
    if (score >= 0.8) return 'success';
    if (score >= 0.6) return 'warning';
    return 'error';
  };

  const getAdherenceText = (score: number) => {
    if (score >= 0.8) return 'Excellent';
    if (score >= 0.6) return 'Good';
    if (score >= 0.4) return 'Fair';
    return 'Poor';
  };

  if (isProcessing) {
    return (
      <Box sx={{ textAlign: 'center', mt: 4 }}>
        <CircularProgress size={48} sx={{ mb: 2 }} />
        <Typography variant="h6" gutterBottom>
          Processing Video...
        </Typography>
        <Typography variant="body2" color="text.secondary">
          AI is analyzing the video content
        </Typography>
        <LinearProgress sx={{ mt: 2 }} />
      </Box>
    );
  }

  if (!analysis) {
    return (
      <Box sx={{ textAlign: 'center', mt: 4, color: 'text.secondary' }}>
        <VideocamIcon sx={{ fontSize: 48, mb: 2 }} />
        <Typography variant="h6" gutterBottom>
          No Video Analysis
        </Typography>
        <Typography variant="body2">
          Upload and process a video to see the analysis results here
        </Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ height: '100%', overflow: 'auto' }}>
      <Stack spacing={2}>
        {/* Video Information */}
        <Paper elevation={1} sx={{ p: 2, bgcolor: 'primary.light', color: 'primary.contrastText' }}>
          <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
            <VideocamIcon />
            <Typography variant="subtitle1" noWrap>
              {analysis.filename}
            </Typography>
          </Stack>
          <Typography variant="body2">
            Duration: {formatTimestamp(analysis.duration)}
          </Typography>
          <Typography variant="body2">
            Events: {analysis.events_detected.length}
          </Typography>
        </Paper>

        {/* Guideline Adherence Score */}
        <Paper elevation={1} sx={{ p: 2 }}>
          <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
            <AssessmentIcon color="primary" />
            <Typography variant="subtitle1">
              Guideline Adherence
            </Typography>
          </Stack>
          
          <Box sx={{ mb: 2 }}>
            <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 1 }}>
              <Typography variant="body2">Overall Score</Typography>
              <Chip 
                label={`${(analysis.guideline_adherence.overall_score * 100).toFixed(0)}%`}
                color={getAdherenceColor(analysis.guideline_adherence.overall_score)}
                size="small"
              />
            </Stack>
            <LinearProgress
              variant="determinate"
              value={analysis.guideline_adherence.overall_score * 100}
              color={getAdherenceColor(analysis.guideline_adherence.overall_score)}
              sx={{ height: 8, borderRadius: 4 }}
            />
            <Typography 
              variant="caption" 
              color={`${getAdherenceColor(analysis.guideline_adherence.overall_score)}.main`}
              sx={{ fontWeight: 'bold' }}
            >
              {getAdherenceText(analysis.guideline_adherence.overall_score)}
            </Typography>
          </Box>

          {analysis.guideline_adherence.violations.length > 0 && (
            <Alert severity="warning" sx={{ mb: 1 }}>
              {analysis.guideline_adherence.violations.length} violation(s) detected
            </Alert>
          )}
        </Paper>

        {/* Accordions for detailed information */}
        <Box>
          {/* Summary */}
          <Accordion 
            expanded={expandedPanel === 'summary'} 
            onChange={handleAccordionChange('summary')}
          >
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Stack direction="row" spacing={1} alignItems="center">
                <TimelineIcon color="primary" />
                <Typography variant="subtitle1">Summary</Typography>
              </Stack>
            </AccordionSummary>
            <AccordionDetails>
              <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap' }}>
                {analysis.summary}
              </Typography>
            </AccordionDetails>
          </Accordion>

          {/* Events */}
          <Accordion 
            expanded={expandedPanel === 'events'} 
            onChange={handleAccordionChange('events')}
          >
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Stack direction="row" spacing={1} alignItems="center">
                <EventIcon color="primary" />
                <Typography variant="subtitle1">
                  Events ({analysis.events_detected.length})
                </Typography>
              </Stack>
            </AccordionSummary>
            <AccordionDetails sx={{ p: 0 }}>
              {analysis.events_detected.length === 0 ? (
                <Typography variant="body2" sx={{ p: 2, color: 'text.secondary' }}>
                  No events detected in this video
                </Typography>
              ) : (
                <List dense>
                  {analysis.events_detected.map((event, index) => (
                    <React.Fragment key={index}>
                      <ListItem>
                        <ListItemIcon>
                          {getEventIcon(event)}
                        </ListItemIcon>
                        <ListItemText
                          primary={
                            <Stack direction="row" spacing={1} alignItems="center">
                              <Typography variant="body2">
                                {event.description}
                              </Typography>
                              <Chip
                                label={formatTimestamp(event.timestamp)}
                                size="small"
                                variant="outlined"
                              />
                            </Stack>
                          }
                          secondary={
                            <Stack direction="row" spacing={1} alignItems="center" sx={{ mt: 0.5 }}>
                              <Chip
                                label={event.event_type.replace('_', ' ')}
                                size="small"
                                color="primary"
                                variant="filled"
                              />
                              <Chip
                                label={`${(event.confidence * 100).toFixed(0)}% confidence`}
                                size="small"
                                variant="outlined"
                              />
                              {event.guideline_violation && (
                                <Chip
                                  label="Violation"
                                  size="small"
                                  color="error"
                                  variant="filled"
                                />
                              )}
                            </Stack>
                          }
                        />
                      </ListItem>
                      {index < analysis.events_detected.length - 1 && <Divider />}
                    </React.Fragment>
                  ))}
                </List>
              )}
            </AccordionDetails>
          </Accordion>

          {/* Recommendations */}
          {analysis.guideline_adherence.recommendations.length > 0 && (
            <Accordion 
              expanded={expandedPanel === 'recommendations'} 
              onChange={handleAccordionChange('recommendations')}
            >
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Stack direction="row" spacing={1} alignItems="center">
                  <CheckCircleIcon color="primary" />
                  <Typography variant="subtitle1">
                    Recommendations
                  </Typography>
                </Stack>
              </AccordionSummary>
              <AccordionDetails>
                <List dense>
                  {analysis.guideline_adherence.recommendations.map((recommendation, index) => (
                    <ListItem key={index}>
                      <ListItemText
                        primary={recommendation}
                        primaryTypographyProps={{ variant: 'body2' }}
                      />
                    </ListItem>
                  ))}
                </List>
              </AccordionDetails>
            </Accordion>
          )}
        </Box>

        {/* Analysis Metadata */}
        <Paper elevation={1} sx={{ p: 2, bgcolor: 'grey.50' }}>
          <Typography variant="caption" color="text.secondary">
            Analysis completed at {new Date(analysis.timestamp).toLocaleString()}
          </Typography>
        </Paper>
      </Stack>
    </Box>
  );
};

export default VideoAnalysisDisplay; 