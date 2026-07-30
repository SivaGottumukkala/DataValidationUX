/**
 * ExcelSingleValidation - Page for validating a single pair of Excel files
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

const ExcelSingleValidation: React.FC = () => {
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
    }, 2000) // Poll every 2 seconds

    return () => clearInterval(interval)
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
    const sourceBase = source.name.replace(/\.(xlsx|xls)$/i, '')

    // Generate report name: just the source filename
    setOutputName(sourceBase)
  }

  const handleSubmit = async () => {
    if (!sourceFile || !targetFile || !outputName) {
      setError('Please select both files and provide an output name')
      return
    }

    setIsSubmitting(true)
    setError('')
    setResult(null)

    try {
      const response = await validationApi.validateExcelSingle(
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

      setJobId(response.job_id)
      setStatus(JobStatus.QUEUED)
      setProgress(0)
      setMessage(response.message)
    } catch (err: any) {
      console.error('Validation error:', err)
      setError(err.response?.data?.detail || err.message || 'Failed to start validation')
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
      {/* Header */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 1 }}>
          Excel File Validation
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Compare two Excel files row-by-row with intelligent matching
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
                  Source File (BOBJ)
                </Typography>
                <FileUploadZone
                  label="Upload source"
                  onFilesSelected={handleSourceFileChange}
                  maxFiles={1}
                  disabled={isSubmitting}
                />
              </Grid>

              <Grid item xs={12} md={6}>
                <Typography variant="caption" sx={{ mb: 1, fontWeight: 500, color: 'text.secondary', display: 'block' }}>
                  Target File (PBI)
                </Typography>
                <FileUploadZone
                  label="Upload target"
                  onFilesSelected={handleTargetFileChange}
                  maxFiles={1}
                  disabled={isSubmitting}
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
      {jobId && status && status !== JobStatus.COMPLETED && (
        <ValidationProgress
          status={status}
          progress={progress}
          message={message}
          error={error}
        />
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

export default ExcelSingleValidation
