/**
 * CsvSingleValidation - Page for validating a single pair of CSV files
 */

import React, { useState, useEffect } from 'react'
import {
  Container,
  Typography,
  Box,
  TextField,
  Button,
  Grid,
  Paper,
  Alert,
} from '@mui/material'
import PlayArrowIcon from '@mui/icons-material/PlayArrow'
import FileUploadZone from '../components/file/FileUploadZone'
import ValidationProgress from '../components/validation/ValidationProgress'
import ValidationResults from '../components/validation/ValidationResults'
import LoadingSpinner from '../components/common/LoadingSpinner'
import ErrorDisplay from '../components/common/ErrorDisplay'
import { validationApi } from '../api/validation'
import { JobStatus, JobResultResponse } from '../types/api'

const CsvSingleValidation: React.FC = () => {
  const [sourceFile, setSourceFile] = useState<File | null>(null)
  const [targetFile, setTargetFile] = useState<File | null>(null)
  const [outputName, setOutputName] = useState<string>('')
  const [keyColumn, setKeyColumn] = useState<string>('')
  const [category, setCategory] = useState<string>('')
  const [devCycle, setDevCycle] = useState<string>('')
  const [developer, setDeveloper] = useState<string>('')
  const [qa, setQa] = useState<string>('')
  const [businessUser, setBusinessUser] = useState<string>('')
  const [jobId, setJobId] = useState<string | null>(null)
  const [status, setStatus] = useState<JobStatus | null>(null)
  const [progress, setProgress] = useState<number>(0)
  const [message, setMessage] = useState<string>('')
  const [error, setError] = useState<string>('')
  const [result, setResult] = useState<JobResultResponse | null>(null)
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false)

  // Restore job state from localStorage on mount
  useEffect(() => {
    const savedJobId = localStorage.getItem('csv-single-job-id')
    const savedJobStatus = localStorage.getItem('csv-single-job-status')

    if (savedJobId && savedJobStatus !== JobStatus.COMPLETED && savedJobStatus !== JobStatus.FAILED) {
      console.log('Restoring job state:', savedJobId, savedJobStatus)
      setJobId(savedJobId)
      setStatus(savedJobStatus as JobStatus)
      setIsSubmitting(true) // Show processing UI

      // Immediately fetch current status
      const fetchCurrentStatus = async () => {
        try {
          const statusResponse = await validationApi.getJobStatus(savedJobId)
          setStatus(statusResponse.status)
          setProgress(statusResponse.progress)
          setMessage(statusResponse.message)

          if (statusResponse.error) {
            setError(statusResponse.error)
          }

          // If completed, fetch results
          if (statusResponse.status === JobStatus.COMPLETED) {
            const resultResponse = await validationApi.getJobResult(savedJobId)
            setResult(resultResponse)
            setIsSubmitting(false)
          } else if (statusResponse.status === JobStatus.FAILED) {
            setIsSubmitting(false)
          }
        } catch (err: any) {
          console.error('Error fetching restored job status:', err)
          // Clear invalid job from storage
          localStorage.removeItem('csv-single-job-id')
          localStorage.removeItem('csv-single-job-status')
          setJobId(null)
          setIsSubmitting(false)
        }
      }

      fetchCurrentStatus()
    }
  }, [])

  // Save job state to localStorage when it changes
  useEffect(() => {
    if (jobId) {
      // Only save if job is NOT completed or failed
      if (status !== JobStatus.COMPLETED && status !== JobStatus.FAILED) {
        localStorage.setItem('csv-single-job-id', jobId)
        if (status) {
          localStorage.setItem('csv-single-job-status', status)
        }
      } else {
        // Immediately clear storage when job completes or fails
        localStorage.removeItem('csv-single-job-id')
        localStorage.removeItem('csv-single-job-status')
        console.log('Cleared localStorage for completed/failed job')
      }
    }
  }, [jobId, status])

  // Poll for job status
  useEffect(() => {
    if (!jobId) {
      console.log('⏸️  No job ID - not polling')
      return
    }

    if (status === JobStatus.COMPLETED) {
      console.log('✅ Job completed - stopping polling')
      return
    }

    if (status === JobStatus.FAILED) {
      console.log('❌ Job failed - stopping polling')
      return
    }

    console.log('🔄 Starting status polling for job:', jobId)

    const interval = setInterval(async () => {
      try {
        console.log('📡 Polling status...')
        const statusResponse = await validationApi.getJobStatus(jobId)
        console.log('📊 Status response:', {
          status: statusResponse.status,
          progress: statusResponse.progress,
          message: statusResponse.message
        })

        setStatus(statusResponse.status)
        setProgress(statusResponse.progress)
        setMessage(statusResponse.message)

        if (statusResponse.error) {
          console.error('⚠️  Job has error:', statusResponse.error)
          setError(statusResponse.error)
        }

        // If completed, fetch results
        if (statusResponse.status === JobStatus.COMPLETED) {
          console.log('🎉 Job completed! Fetching results...')
          const resultResponse = await validationApi.getJobResult(jobId)
          console.log('📄 Results:', resultResponse)
          setResult(resultResponse)
        }
      } catch (err: any) {
        console.error('❌ Error polling status:', err)
        setError(err.message || 'Failed to get job status')
      }
    }, 2000) // Poll every 2 seconds

    return () => {
      console.log('🛑 Cleaning up polling interval')
      clearInterval(interval)
    }
  }, [jobId, status])

  const handleSourceFileChange = (files: File[]) => {
    const file = files[0] || null
    setSourceFile(file)

    // Auto-generate report name when both files are selected
    if (file && targetFile) {
      generateReportName(file, targetFile)
    }
  }

  const handleTargetFileChange = (files: File[]) => {
    const file = files[0] || null
    setTargetFile(file)

    // Auto-generate report name when both files are selected
    if (sourceFile && file) {
      generateReportName(sourceFile, file)
    }
  }

  const generateReportName = (source: File, target: File) => {
    // Extract base name without extension from source file only
    const sourceBase = source.name.replace(/\.csv$/i, '')

    // Generate report name: just the source filename
    setOutputName(sourceBase)
  }

  const handleSubmit = async () => {
    if (!sourceFile || !targetFile || !outputName) {
      setError('Please select both files and provide an output name')
      return
    }

    console.log('🚀 Starting CSV validation...')
    console.log('Source file:', sourceFile.name)
    console.log('Target file:', targetFile.name)
    console.log('Output name:', outputName)

    setIsSubmitting(true)
    setError('')
    setResult(null)

    try {
      console.log('📤 Sending validation request...')

      // Add timeout wrapper
      const timeoutPromise = new Promise((_, reject) =>
        setTimeout(() => reject(new Error('Request timeout after 30 seconds')), 30000)
      )

      const validationPromise = validationApi.validateCsvSingle(
        sourceFile,
        targetFile,
        outputName,
        keyColumn || undefined,
        {
          category,
          devCycle,
          developer,
          qa,
          businessUser,
        }
      )

      const response = await Promise.race([validationPromise, timeoutPromise]) as any

      console.log('✅ Got response:', response)
      console.log('Job ID:', response.job_id)
      console.log('Status:', response.status)

      setJobId(response.job_id)
      setStatus(JobStatus.QUEUED)
      setProgress(0)
      setMessage(response.message)

      console.log('✅ State updated - polling should start')
    } catch (err: any) {
      console.error('❌ Validation error:', err)
      console.error('Error response:', err.response)

      let errorMessage = 'Failed to start validation'

      if (err.message === 'Request timeout after 30 seconds') {
        errorMessage = 'Request timed out. Please check if the backend server is running on http://localhost:8000'
      } else if (err.message === 'Network Error' || err.code === 'ERR_NETWORK') {
        errorMessage = 'Cannot connect to backend server. Please ensure the backend is running on http://localhost:8000'
      } else if (err.response) {
        errorMessage = err.response.data?.detail || err.response.statusText || errorMessage
      } else {
        errorMessage = err.message || errorMessage
      }

      setError(errorMessage)
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleDownloadReport = async () => {
    if (!jobId) return

    try {
      console.log('Downloading report for job:', jobId)
      const blob = await validationApi.downloadReport(jobId)
      console.log('Received blob:', blob.size, 'bytes, type:', blob.type)

      // Ensure blob has correct MIME type
      const excelBlob = new Blob([blob], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
      })

      const url = window.URL.createObjectURL(excelBlob)
      const a = document.createElement('a')
      a.href = url

      // Use the actual report filename if available
      const filename = result?.report_filename || `${outputName}_validation_report.xlsx`
      a.download = filename

      document.body.appendChild(a)
      a.click()

      // Cleanup
      setTimeout(() => {
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      }, 100)

      console.log('Download triggered successfully:', filename)
    } catch (err: any) {
      console.error('Download error:', err)
      const errorMsg = err.response?.data?.detail || err.message || 'Failed to download report'
      setError(`Download failed: ${errorMsg}`)
    }
  }

  const handleReset = () => {
    setSourceFile(null)
    setTargetFile(null)
    setOutputName('')
    setKeyColumn('')
    setCategory('')
    setDevCycle('')
    setDeveloper('')
    setQa('')
    setBusinessUser('')
    setJobId(null)
    setStatus(null)
    setProgress(0)
    setMessage('')
    setError('')
    setResult(null)
  }

  return (
    <Container maxWidth="md" sx={{ py: 3 }}>
      {/* Debug Info */}
      {jobId && (
        <Alert severity="info" sx={{ mb: 2 }}>
          <strong>Debug:</strong> Job ID: {jobId} | Status: {status || 'none'} | Progress: {progress}%
        </Alert>
      )}

      {/* Header */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 1 }}>
          CSV File Validation
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Compare two CSV files row-by-row with intelligent matching
        </Typography>
      </Box>

      {!jobId && (
        <Paper
          elevation={0}
          sx={{
            p: 3,
            border: '1px solid',
            borderColor: 'divider',
            borderRadius: 2,
          }}
        >
          {/* File Upload Section */}
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" sx={{ mb: 2, fontWeight: 600, fontSize: '0.95rem' }}>
              Upload Files
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <Typography variant="caption" sx={{ mb: 1, fontWeight: 500, color: 'text.secondary', display: 'block' }}>
                  Source CSV File
                </Typography>
                <FileUploadZone
                  label="Upload source CSV"
                  onFilesSelected={handleSourceFileChange}
                  maxFiles={1}
                  disabled={isSubmitting}
                  acceptedFileTypes={{
                    'text/csv': ['.csv'],
                    'application/vnd.ms-excel': ['.csv'],
                    'application/csv': ['.csv'],
                    'text/comma-separated-values': ['.csv'],
                  }}
                />
              </Grid>

              <Grid item xs={12} md={6}>
                <Typography variant="caption" sx={{ mb: 1, fontWeight: 500, color: 'text.secondary', display: 'block' }}>
                  Target CSV File
                </Typography>
                <FileUploadZone
                  label="Upload target CSV"
                  onFilesSelected={handleTargetFileChange}
                  maxFiles={1}
                  disabled={isSubmitting}
                  acceptedFileTypes={{
                    'text/csv': ['.csv'],
                    'application/vnd.ms-excel': ['.csv'],
                    'application/csv': ['.csv'],
                    'text/comma-separated-values': ['.csv'],
                  }}
                />
              </Grid>
            </Grid>
          </Box>

          {/* Configuration Section */}
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" sx={{ mb: 2, fontWeight: 600, fontSize: '0.95rem' }}>
              Configuration
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} md={8}>
                <TextField
                  fullWidth
                  label="Report Name"
                  value={outputName}
                  onChange={(e) => setOutputName(e.target.value)}
                  required
                  disabled={isSubmitting}
                  placeholder="Auto-generated"
                  size="small"
                  variant="outlined"
                />
              </Grid>

              <Grid item xs={12} md={4}>
                <TextField
                  fullWidth
                  label="Key Column"
                  value={keyColumn}
                  onChange={(e) => setKeyColumn(e.target.value)}
                  disabled={isSubmitting}
                  placeholder="Optional"
                  size="small"
                  variant="outlined"
                />
              </Grid>
            </Grid>
          </Box>

          {/* Metadata Section */}
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" sx={{ mb: 2, fontWeight: 600, fontSize: '0.95rem' }}>
              Metadata (Optional)
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Category"
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  disabled={isSubmitting}
                  placeholder="e.g., Financial, Operations"
                  size="small"
                  variant="outlined"
                />
              </Grid>

              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Dev Cycle"
                  value={devCycle}
                  onChange={(e) => setDevCycle(e.target.value)}
                  disabled={isSubmitting}
                  placeholder="e.g., Sprint 23, Q2 2026"
                  size="small"
                  variant="outlined"
                />
              </Grid>

              <Grid item xs={12} md={4}>
                <TextField
                  fullWidth
                  label="Developer"
                  value={developer}
                  onChange={(e) => setDeveloper(e.target.value)}
                  disabled={isSubmitting}
                  placeholder="Name"
                  size="small"
                  variant="outlined"
                />
              </Grid>

              <Grid item xs={12} md={4}>
                <TextField
                  fullWidth
                  label="QA"
                  value={qa}
                  onChange={(e) => setQa(e.target.value)}
                  disabled={isSubmitting}
                  placeholder="Name"
                  size="small"
                  variant="outlined"
                />
              </Grid>

              <Grid item xs={12} md={4}>
                <TextField
                  fullWidth
                  label="Business User"
                  value={businessUser}
                  onChange={(e) => setBusinessUser(e.target.value)}
                  disabled={isSubmitting}
                  placeholder="Name"
                  size="small"
                  variant="outlined"
                />
              </Grid>
            </Grid>
          </Box>

          {error && (
            <Box sx={{ mb: 2 }}>
              <ErrorDisplay error={error} />
            </Box>
          )}

          {/* Submit Button */}
          <Button
            variant="contained"
            size="medium"
            fullWidth
            startIcon={<PlayArrowIcon />}
            onClick={handleSubmit}
            disabled={!sourceFile || !targetFile || !outputName || isSubmitting}
            sx={{
              py: 1.25,
              fontSize: '0.9rem',
              fontWeight: 600,
            }}
          >
            {isSubmitting ? 'Starting...' : 'Start Validation'}
          </Button>
        </Paper>
      )}

      {/* Progress Display */}
      {jobId && status && status !== JobStatus.COMPLETED && status !== JobStatus.FAILED && (
        <Box sx={{ my: 3 }}>
          <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
            Validation in Progress
          </Typography>
          <ValidationProgress
            status={status}
            progress={progress}
            message={message}
            error={error}
          />
        </Box>
      )}

      {/* Results Display */}
      {result && status === JobStatus.COMPLETED && (
        <>
          <Alert severity="success" sx={{ my: 2 }}>
            Validation completed successfully!
          </Alert>
          <ValidationResults result={result} onDownloadReport={handleDownloadReport} />
          <Button variant="outlined" onClick={handleReset} sx={{ mt: 2 }}>
            Start New Validation
          </Button>
        </>
      )}

      {/* Failed State */}
      {status === JobStatus.FAILED && (
        <>
          <Alert severity="error" sx={{ my: 2 }}>
            Validation failed. Please check the error message and try again.
          </Alert>
          <Button variant="outlined" onClick={handleReset} sx={{ mt: 2 }}>
            Start New Validation
          </Button>
        </>
      )}
    </Container>
  )
}

export default CsvSingleValidation
