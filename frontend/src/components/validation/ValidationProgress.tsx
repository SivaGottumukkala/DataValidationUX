/**
 * ValidationProgress - Shows validation progress with status
 */

import React from 'react'
import { Box, Typography, LinearProgress, Paper, Chip } from '@mui/material'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import ErrorIcon from '@mui/icons-material/Error'
import HourglassEmptyIcon from '@mui/icons-material/HourglassEmpty'
import AutorenewIcon from '@mui/icons-material/Autorenew'
import { JobStatus } from '../../types/api'

interface ValidationProgressProps {
  status: JobStatus
  progress: number
  message: string
  error?: string
}

const ValidationProgress: React.FC<ValidationProgressProps> = ({
  status,
  progress,
  message,
  error,
}) => {
  const getStatusConfig = () => {
    switch (status) {
      case JobStatus.COMPLETED:
        return {
          color: 'success' as const,
          bgColor: '#f0fdf4',
          borderColor: '#86efac',
          barColor: '#10b981',
          textColor: '#059669',
        }
      case JobStatus.FAILED:
        return {
          color: 'error' as const,
          bgColor: '#fef2f2',
          borderColor: '#fca5a5',
          barColor: '#ef4444',
          textColor: '#dc2626',
        }
      case JobStatus.PROCESSING:
        return {
          color: 'primary' as const,
          bgColor: '#eff6ff',
          borderColor: '#93c5fd',
          barColor: '#3b82f6',
          textColor: '#2563eb',
        }
      default:
        return {
          color: 'default' as const,
          bgColor: '#f8fafc',
          borderColor: '#cbd5e1',
          barColor: '#64748b',
          textColor: '#475569',
        }
    }
  }

  const getStatusIcon = () => {
    switch (status) {
      case JobStatus.COMPLETED:
        return <CheckCircleIcon />
      case JobStatus.FAILED:
        return <ErrorIcon />
      case JobStatus.PROCESSING:
        return <AutorenewIcon sx={{ animation: 'spin 2s linear infinite', '@keyframes spin': { '0%': { transform: 'rotate(0deg)' }, '100%': { transform: 'rotate(360deg)' } } }} />
      default:
        return <HourglassEmptyIcon />
    }
  }

  const config = getStatusConfig()

  return (
    <Paper
      elevation={0}
      sx={{
        p: 2.5,
        my: 2,
        border: '1px solid',
        borderColor: config.borderColor,
        bgcolor: config.bgColor,
        borderRadius: 2,
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      <Box
        sx={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: '3px',
          bgcolor: config.barColor,
        }}
      />

      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
        <Chip
          icon={getStatusIcon()}
          label={status.toUpperCase()}
          color={config.color}
          size="small"
          sx={{
            mr: 1.5,
            fontWeight: 600,
            fontSize: '0.75rem',
          }}
        />
        <Box sx={{ flexGrow: 1 }}>
          <Typography variant="body2" sx={{ fontWeight: 500, fontSize: '0.875rem' }}>
            {message}
          </Typography>
        </Box>
        <Typography
          variant="h6"
          sx={{
            fontWeight: 700,
            color: config.textColor,
            fontSize: '1.1rem',
          }}
        >
          {progress}%
        </Typography>
      </Box>

      <LinearProgress
        variant="determinate"
        value={progress}
        sx={{
          height: 6,
          borderRadius: 3,
          bgcolor: '#e2e8f0',
          '& .MuiLinearProgress-bar': {
            borderRadius: 3,
            bgcolor: config.barColor,
          },
        }}
      />

      {error && (
        <Box
          sx={{
            mt: 2,
            p: 1.5,
            bgcolor: '#fee2e2',
            borderRadius: 1,
            border: '1px solid #fca5a5',
          }}
        >
          <Typography variant="caption" color="error" sx={{ fontWeight: 500, fontSize: '0.8rem' }}>
            Error: {error}
          </Typography>
        </Box>
      )}
    </Paper>
  )
}

export default ValidationProgress
