/**
 * FileUploadZone - Drag & drop file upload component
 */

import React, { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Box, Typography, Paper, Chip, alpha } from '@mui/material'
import CloudUploadIcon from '@mui/icons-material/CloudUpload'
import InsertDriveFileIcon from '@mui/icons-material/InsertDriveFile'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'

interface FileUploadZoneProps {
  onFilesSelected: (files: File[]) => void
  acceptedFileTypes?: Record<string, string[]>
  maxFiles?: number
  label: string
  disabled?: boolean
}

const FileUploadZone: React.FC<FileUploadZoneProps> = ({
  onFilesSelected,
  acceptedFileTypes = {
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
    'application/vnd.ms-excel': ['.xls'],
  },
  maxFiles = 1,
  label,
  disabled = false,
}) => {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      onFilesSelected(acceptedFiles)
    },
    [onFilesSelected]
  )

  const { getRootProps, getInputProps, isDragActive, acceptedFiles } = useDropzone({
    onDrop,
    accept: acceptedFileTypes,
    maxFiles,
    disabled,
  })

  const hasFiles = acceptedFiles.length > 0

  return (
    <Box>
      <Paper
        elevation={hasFiles ? 0 : 0}
        {...getRootProps()}
        sx={{
          p: 1.5,
          minHeight: 100,
          border: '1px dashed',
          borderColor: hasFiles ? 'success.main' : isDragActive ? 'primary.main' : 'grey.400',
          backgroundColor: hasFiles ? alpha('#10b981', 0.05) : isDragActive ? alpha('#2563eb', 0.05) : disabled ? 'action.disabledBackground' : 'background.paper',
          cursor: disabled ? 'not-allowed' : 'pointer',
          textAlign: 'center',
          transition: 'all 0.2s ease',
          position: 'relative',
          '&:hover': disabled ? {} : {
            borderColor: hasFiles ? 'success.dark' : 'primary.main',
            backgroundColor: hasFiles ? alpha('#10b981', 0.08) : alpha('#2563eb', 0.08),
          },
        }}
      >
        <input {...getInputProps()} />

        {hasFiles ? (
          <CheckCircleIcon sx={{ fontSize: 32, color: 'success.main', mb: 0.5 }} />
        ) : (
          <CloudUploadIcon sx={{ fontSize: 32, color: isDragActive ? 'primary.main' : 'text.secondary', mb: 0.5 }} />
        )}

        <Typography variant="body2" sx={{ fontWeight: 500, fontSize: '0.85rem', mb: 0.5 }}>
          {label}
        </Typography>

        <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.75rem' }}>
          {hasFiles
            ? 'File selected'
            : isDragActive
            ? 'Drop here'
            : 'Drag or click'}
        </Typography>
      </Paper>

      {acceptedFiles.length > 0 && (
        <Box sx={{ mt: 1.5 }}>
          {acceptedFiles.map((file) => (
            <Box
              key={file.name}
              sx={{
                display: 'flex',
                alignItems: 'center',
                p: 1,
                border: '1px solid',
                borderColor: 'success.light',
                bgcolor: alpha('#10b981', 0.05),
                borderRadius: 1,
              }}
            >
              <InsertDriveFileIcon sx={{ color: 'success.main', fontSize: 18, mr: 1 }} />
              <Box sx={{ flexGrow: 1, minWidth: 0 }}>
                <Typography variant="caption" sx={{ fontWeight: 600, display: 'block', fontSize: '0.75rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {file.name}
                </Typography>
                <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                  {(file.size / 1024).toFixed(1)} KB
                </Typography>
              </Box>
              <CheckCircleIcon sx={{ color: 'success.main', fontSize: 16 }} />
            </Box>
          ))}
        </Box>
      )}
    </Box>
  )
}

export default FileUploadZone
