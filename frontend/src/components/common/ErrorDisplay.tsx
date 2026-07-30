/**
 * ErrorDisplay - Enhanced error message component with detailed explanations
 */

import React from 'react'
import { Alert, AlertTitle, Box, Typography, List, ListItem, ListItemIcon, ListItemText, Button } from '@mui/material'
import ErrorIcon from '@mui/icons-material/Error'
import InfoIcon from '@mui/icons-material/Info'
import RefreshIcon from '@mui/icons-material/Refresh'

interface ErrorDisplayProps {
  error: string | Error
  title?: string
  onRetry?: () => void
}

const ErrorDisplay: React.FC<ErrorDisplayProps> = ({ error, title = 'Error Occurred', onRetry }) => {
  const errorMessage = typeof error === 'string' ? error : error.message

  // Parse error message for common issues and provide helpful solutions
  const getErrorDetails = (msg: string) => {
    const lowerMsg = msg.toLowerCase()

    // File upload errors
    if (lowerMsg.includes('file') && (lowerMsg.includes('not') || lowerMsg.includes('invalid'))) {
      return {
        type: 'File Error',
        message: errorMessage,
        suggestions: [
          'Ensure the file format is correct (.xlsx, .xls, .csv, or .pdf)',
          'Check that the file is not corrupted or password-protected',
          'Verify the file size is under the maximum limit',
          'Make sure both source and target files are uploaded'
        ]
      }
    }

    // Network/Connection errors
    if (lowerMsg.includes('network') || lowerMsg.includes('fetch') || lowerMsg.includes('connection') || lowerMsg.includes('502') || lowerMsg.includes('500')) {
      return {
        type: 'Connection Error',
        message: errorMessage,
        suggestions: [
          'Check your internet connection',
          'Verify the backend server is running',
          'The server may be processing a large file - please wait',
          'Try refreshing the page and uploading again'
        ]
      }
    }

    // Validation errors
    if (lowerMsg.includes('validation') || lowerMsg.includes('mismatch') || lowerMsg.includes('column')) {
      return {
        type: 'Validation Error',
        message: errorMessage,
        suggestions: [
          'Check that source and target files have compatible structures',
          'Verify column names match between files',
          'Ensure data types are consistent',
          'Review the validation report for detailed mismatches'
        ]
      }
    }

    // Job/Processing errors
    if (lowerMsg.includes('job') || lowerMsg.includes('processing') || lowerMsg.includes('failed')) {
      return {
        type: 'Processing Error',
        message: errorMessage,
        suggestions: [
          'The validation job may have encountered an issue',
          'Check if the files contain valid data',
          'Try with smaller files to isolate the issue',
          'Contact support if the error persists'
        ]
      }
    }

    // Permission/Auth errors
    if (lowerMsg.includes('permission') || lowerMsg.includes('unauthorized') || lowerMsg.includes('forbidden')) {
      return {
        type: 'Permission Error',
        message: errorMessage,
        suggestions: [
          'You may not have permission to access this resource',
          'Try logging in again',
          'Contact your administrator for access'
        ]
      }
    }

    // Timeout errors
    if (lowerMsg.includes('timeout') || lowerMsg.includes('timed out')) {
      return {
        type: 'Timeout Error',
        message: errorMessage,
        suggestions: [
          'The operation took too long to complete',
          'Try processing smaller files',
          'The server may be under heavy load - try again later',
          'For very large files, consider using batch processing'
        ]
      }
    }

    // Generic error
    return {
      type: 'Error',
      message: errorMessage,
      suggestions: [
        'Please try the operation again',
        'If the error persists, contact support',
        'Include this error message when reporting the issue'
      ]
    }
  }

  const errorDetails = getErrorDetails(errorMessage)

  return (
    <Box sx={{ my: 2 }}>
      <Alert
        severity="error"
        icon={<ErrorIcon fontSize="large" />}
        sx={{
          '& .MuiAlert-message': { width: '100%' },
          border: '2px solid',
          borderColor: 'error.main',
          borderRadius: 2
        }}
      >
        <AlertTitle sx={{ fontSize: '1.1rem', fontWeight: 600, mb: 1 }}>
          {errorDetails.type}
        </AlertTitle>

        <Typography
          variant="body1"
          sx={{
            mb: 2,
            p: 1.5,
            bgcolor: 'rgba(211, 47, 47, 0.08)',
            borderRadius: 1,
            fontFamily: 'monospace',
            fontSize: '0.9rem',
            color: 'error.dark',
            wordBreak: 'break-word'
          }}
        >
          {errorDetails.message}
        </Typography>

        <Box sx={{ mt: 2 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
            <InfoIcon sx={{ fontSize: 20, mr: 1, color: 'info.main' }} />
            <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
              Possible Solutions:
            </Typography>
          </Box>

          <List dense sx={{ pl: 2 }}>
            {errorDetails.suggestions.map((suggestion, index) => (
              <ListItem key={index} sx={{ py: 0.5, px: 0 }}>
                <ListItemIcon sx={{ minWidth: 32 }}>
                  <Box
                    sx={{
                      width: 6,
                      height: 6,
                      borderRadius: '50%',
                      bgcolor: 'error.main'
                    }}
                  />
                </ListItemIcon>
                <ListItemText
                  primary={suggestion}
                  primaryTypographyProps={{
                    fontSize: '0.875rem',
                    color: 'text.primary'
                  }}
                />
              </ListItem>
            ))}
          </List>
        </Box>

        {onRetry && (
          <Box sx={{ mt: 2, display: 'flex', justifyContent: 'flex-end' }}>
            <Button
              variant="contained"
              color="error"
              startIcon={<RefreshIcon />}
              onClick={onRetry}
              size="small"
            >
              Try Again
            </Button>
          </Box>
        )}
      </Alert>
    </Box>
  )
}

export default ErrorDisplay
