/**
 * CsvBatchValidation - Page for batch validating multiple CSV file pairs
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
  LinearProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  IconButton,
  Collapse,
} from '@mui/material'
import PlayArrowIcon from '@mui/icons-material/PlayArrow'
import DownloadIcon from '@mui/icons-material/Download'
import ExpandMoreIcon from '@mui/icons-material/ExpandMore'
import ExpandLessIcon from '@mui/icons-material/ExpandLess'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import ErrorIcon from '@mui/icons-material/Error'
import FileUploadZone from '../components/file/FileUploadZone'
import ValidationProgress from '../components/validation/ValidationProgress'
import ValidationResults from '../components/validation/ValidationResults'
import BatchValidationResults from '../components/validation/BatchValidationResults'
import { validationApi } from '../api/validation'
import { JobStatus, JobResultResponse } from '../types/api'

const CsvBatchValidation: React.FC = () => {
  const [files, setFiles] = useState<File[]>([])
  const [pattern, setPattern] = useState<string>('Source,Target')
  const [jobId, setJobId] = useState<string | null>(null)
  const [status, setStatus] = useState<JobStatus | null>(null)
  const [progress, setProgress] = useState<number>(0)
  const [message, setMessage] = useState<string>('')
  const [error, setError] = useState<string>('')
  const [pairsDetected, setPairsDetected] = useState<number>(0)
  const [result, setResult] = useState<JobResultResponse | null>(null)
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false)

  // Restore job state from localStorage on mount
  useEffect(() => {
    const savedJobId = localStorage.getItem('csv-batch-job-id')
    const savedJobStatus = localStorage.getItem('csv-batch-job-status')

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
          localStorage.removeItem('csv-batch-job-id')
          localStorage.removeItem('csv-batch-job-status')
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
        localStorage.setItem('csv-batch-job-id', jobId)
        if (status) {
          localStorage.setItem('csv-batch-job-status', status)
        }
      } else {
        // Immediately clear storage when job completes or fails
        localStorage.removeItem('csv-batch-job-id')
        localStorage.removeItem('csv-batch-job-status')
        console.log('Cleared localStorage for completed/failed job')
      }
    }
  }, [jobId, status])
  const [expandedReport, setExpandedReport] = useState<string | null>(null)
  const [expandedSheet, setExpandedSheet] = useState<string | null>(null)

  // Poll for job status
  useEffect(() => {
    if (!jobId || status === JobStatus.COMPLETED || status === JobStatus.FAILED) {
      return
    }

    const interval = setInterval(async () => {
      try {
        const statusResponse = await validationApi.getJobStatus(jobId)
        setStatus(statusResponse.status)
        setProgress(statusResponse.progress)
        setMessage(statusResponse.message)

        if (statusResponse.error) {
          setError(statusResponse.error)
        }

        // If completed, fetch results
        if (statusResponse.status === JobStatus.COMPLETED) {
          const resultResponse = await validationApi.getJobResult(jobId)
          setResult(resultResponse)
        }
      } catch (err: any) {
        console.error('Error polling status:', err)
        setError(err.message || 'Failed to get job status')
      }
    }, 2000)

    return () => clearInterval(interval)
  }, [jobId, status])

  const handleFilesChange = (selectedFiles: File[]) => {
    setFiles(selectedFiles)
  }

  const handleSubmit = async () => {
    if (files.length < 2) {
      setError('Please upload at least 2 files for batch validation')
      return
    }

    setIsSubmitting(true)
    setError('')
    setResult(null)

    try {
      const response = await validationApi.validateCsvBatch(files, pattern)

      setJobId(response.job_id)
      setStatus(JobStatus.QUEUED)
      setProgress(0)
      setMessage(response.message)
      setPairsDetected(response.pairs_detected || 0)
    } catch (err: any) {
      console.error('Validation error:', err)
      setError(err.response?.data?.detail || err.message || 'Failed to start validation')
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleDownloadReport = async (reportName?: string) => {
    if (!jobId) return

    try {
      let blob: Blob
      let filename: string

      if (reportName) {
        // Download specific report
        const response = await validationApi.downloadBatchReport(jobId, reportName)
        blob = response
        filename = `${reportName}_Report.xlsx`
      } else {
        // Download index report
        blob = await validationApi.downloadReport(jobId)
        filename = result?.report_filename || 'batch_validation_index.xlsx'
      }

      const excelBlob = new Blob([blob], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
      })

      const url = window.URL.createObjectURL(excelBlob)
      const a = document.createElement('a')
      a.href = url
      a.download = filename
      document.body.appendChild(a)
      a.click()

      setTimeout(() => {
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      }, 100)
    } catch (err: any) {
      console.error('Download error:', err)
      setError(`Download failed: ${err.response?.data?.detail || err.message}`)
    }
  }

  const handleReset = () => {
    setFiles([])
    setPattern('Source,Target')
    setJobId(null)
    setStatus(null)
    setProgress(0)
    setMessage('')
    setError('')
    setResult(null)
    setPairsDetected(0)
    setExpandedResult(null)
  }

  const toggleReportExpand = (reportName: string) => {
    setExpandedReport(expandedReport === reportName ? null : reportName)
  }

  const toggleSheetExpand = (sheetKey: string) => {
    setExpandedSheet(expandedSheet === sheetKey ? null : sheetKey)
  }

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      {/* Header */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 1 }}>
          CSV Batch Validation
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Upload multiple CSV files and auto-detect pairs for batch validation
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
            <FileUploadZone
              label={`Upload multiple CSV files (${files.length} selected)`}
              onFilesSelected={handleFilesChange}
              maxFiles={50}
              disabled={isSubmitting}
              acceptedFileTypes={{
                'text/csv': ['.csv'],
                'application/vnd.ms-excel': ['.csv'],
                'application/csv': ['.csv'],
                'text/comma-separated-values': ['.csv'],
              }}
            />
            {files.length > 0 && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="caption" color="text.secondary">
                  Files selected: {files.map(f => f.name).join(', ')}
                </Typography>
              </Box>
            )}
          </Box>

          {/* Configuration Section */}
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" sx={{ mb: 2, fontWeight: 600, fontSize: '0.95rem' }}>
              Pairing Pattern
            </Typography>
            <TextField
              fullWidth
              label="File Pattern (source prefix, target prefix)"
              value={pattern}
              onChange={(e) => setPattern(e.target.value)}
              disabled={isSubmitting}
              placeholder="e.g., BOBJ,PBI or Source_,Target_"
              size="small"
              variant="outlined"
              helperText="Files starting with first prefix will be matched with second prefix"
            />
          </Box>

          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          {/* Submit Button */}
          <Button
            variant="contained"
            size="medium"
            fullWidth
            startIcon={<PlayArrowIcon />}
            onClick={handleSubmit}
            disabled={files.length < 2 || isSubmitting}
            sx={{
              py: 1.25,
              fontSize: '0.9rem',
              fontWeight: 600,
            }}
          >
            {isSubmitting ? 'Starting...' : `Start Batch Validation (${files.length} files)`}
          </Button>
        </Paper>
      )}

      {/* Progress Display */}
      {jobId && status && status !== JobStatus.COMPLETED && (
        <Box>
          <ValidationProgress
            status={status}
            progress={progress}
            message={message}
            error={error}
          />
          {pairsDetected > 0 && (
            <Alert severity="info" sx={{ mt: 2 }}>
              Processing {pairsDetected} file pair(s)...
            </Alert>
          )}
        </Box>
      )}

      {/* Results Display */}
      {result && status === JobStatus.COMPLETED && (
        <>
          <Alert severity="success" sx={{ mb: 2 }}>
            Batch validation completed! {pairsDetected} pair(s) processed.
          </Alert>

          {/* Summary Cards */}
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid item xs={6} sm={3}>
              <Paper elevation={0} sx={{ p: 2, border: '1px solid', borderColor: 'divider' }}>
                <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.75rem' }}>
                  Pairs Processed
                </Typography>
                <Typography variant="h5" sx={{ fontWeight: 600 }}>{pairsDetected}</Typography>
              </Paper>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Paper elevation={0} sx={{ p: 2, border: '1px solid', borderColor: 'divider' }}>
                <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.75rem' }}>
                  Total Sheets
                </Typography>
                <Typography variant="h5" sx={{ fontWeight: 600 }}>{result.metrics.sheets_validated}</Typography>
              </Paper>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Paper elevation={0} sx={{ p: 2, border: '1px solid', borderColor: 'divider' }}>
                <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.75rem' }}>
                  Total Rows
                </Typography>
                <Typography variant="h5" sx={{ fontWeight: 600 }}>{result.metrics.total_rows}</Typography>
              </Paper>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Paper
                elevation={0}
                sx={{
                  p: 2,
                  border: '1px solid',
                  borderColor: result.metrics.match_percentage >= 95 ? 'success.light' : 'warning.light',
                  bgcolor: result.metrics.match_percentage >= 95 ? 'success.lighter' : 'warning.lighter'
                }}
              >
                <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.75rem' }}>
                  Overall Match
                </Typography>
                <Typography
                  variant="h5"
                  sx={{
                    fontWeight: 600,
                    color: result.metrics.match_percentage >= 95 ? 'success.main' : 'warning.main'
                  }}
                >
                  {result.metrics.match_percentage.toFixed(1)}%
                </Typography>
              </Paper>
            </Grid>
          </Grid>

          <BatchValidationResults result={result} jobId={jobId} onDownloadReport={handleDownloadReport} />

          {/* Defect Summary (if available) */}
          {result.defect_summary && (
            <ValidationResults result={result} onDownloadReport={handleDownloadReport} />
          )}

          {/* Download Button */}
          <Button
            variant="contained"
            startIcon={<DownloadIcon />}
            onClick={handleDownloadReport}
            size="medium"
            fullWidth
            sx={{
              py: 1.25,
              fontSize: '0.9rem',
              fontWeight: 600,
              mb: 2,
            }}
          >
            Download Index Report
          </Button>

          <Button variant="outlined" onClick={handleReset} fullWidth>
            Start New Batch Validation
          </Button>
        </>
      )}

      {/* Failed State */}
      {status === JobStatus.FAILED && (
        <>
          <Alert severity="error" sx={{ my: 2 }}>
            Batch validation failed. Please check the error message and try again.
          </Alert>
          <Button variant="outlined" onClick={handleReset} sx={{ mt: 2 }}>
            Start New Batch Validation
          </Button>
        </>
      )}
    </Container>
  )
}

export default CsvBatchValidation
