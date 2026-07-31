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
  Select,
  MenuItem,
  FormControl,
  InputLabel,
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
  const [usersConfig, setUsersConfig] = useState<any>(null)

  // Restore job state from localStorage on mount
  useEffect(() => {
    const savedJobId = localStorage.getItem('excel-single-job-id')
    const savedJobStatus = localStorage.getItem('excel-single-job-status')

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
          localStorage.removeItem('excel-single-job-id')
          localStorage.removeItem('excel-single-job-status')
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
        localStorage.setItem('excel-single-job-id', jobId)
        if (status) {
          localStorage.setItem('excel-single-job-status', status)
        }
      } else {
        // Immediately clear storage when job completes or fails
        localStorage.removeItem('excel-single-job-id')
        localStorage.removeItem('excel-single-job-status')
        console.log('Cleared localStorage for completed/failed job')
      }
    }
  }, [jobId, status])

  // Load users configuration
  useEffect(() => {
    const loadConfig = async () => {
      try {
        const config = await validationApi.getUsersConfig()
        setUsersConfig(config)
      } catch (err) {
        console.error('Error loading users config:', err)
      }
    }
    loadConfig()
  }, [])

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

  const handleReset = () => {
    // Clear all state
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
    setIsSubmitting(false)

    // Clear localStorage
    localStorage.removeItem('excel-single-job-id')
    localStorage.removeItem('excel-single-job-status')

    console.log('Reset to initial state')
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
                <FormControl fullWidth size="small" disabled={isSubmitting} variant="outlined">
                  <InputLabel id="category-label">Category</InputLabel>
                  <Select
                    labelId="category-label"
                    value={category}
                    label="Category"
                    onChange={(e) => setCategory(e.target.value)}
                    sx={{ minWidth: 200 }}
                  >
                    <MenuItem value="">
                      <em>None</em>
                    </MenuItem>
                    {usersConfig?.categories?.map((cat: string) => (
                      <MenuItem key={cat} value={cat}>
                        {cat}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>

              <Grid item xs={12} md={6}>
                <FormControl fullWidth size="small" disabled={isSubmitting} variant="outlined">
                  <InputLabel id="dev-cycle-label">Dev Cycle</InputLabel>
                  <Select
                    labelId="dev-cycle-label"
                    value={devCycle}
                    label="Dev Cycle"
                    onChange={(e) => setDevCycle(e.target.value)}
                    sx={{ minWidth: 200 }}
                  >
                    <MenuItem value="">
                      <em>None</em>
                    </MenuItem>
                    {usersConfig?.dev_cycles?.map((cycle: string) => (
                      <MenuItem key={cycle} value={cycle}>
                        {cycle}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>

              <Grid item xs={12} md={4}>
                <FormControl fullWidth size="small" disabled={isSubmitting} variant="outlined">
                  <InputLabel id="developer-label">Developer</InputLabel>
                  <Select
                    labelId="developer-label"
                    value={developer}
                    label="Developer"
                    onChange={(e) => setDeveloper(e.target.value)}
                    sx={{ minWidth: 150 }}
                  >
                    <MenuItem value="">
                      <em>None</em>
                    </MenuItem>
                    {usersConfig?.developers?.map((dev: string) => (
                      <MenuItem key={dev} value={dev}>
                        {dev}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>

              <Grid item xs={12} md={4}>
                <FormControl fullWidth size="small" disabled={isSubmitting} variant="outlined">
                  <InputLabel id="qa-label">QA</InputLabel>
                  <Select
                    labelId="qa-label"
                    value={qa}
                    label="QA"
                    onChange={(e) => setQa(e.target.value)}
                    sx={{ minWidth: 150 }}
                  >
                    <MenuItem value="">
                      <em>None</em>
                    </MenuItem>
                    {usersConfig?.qa_testers?.map((tester: string) => (
                      <MenuItem key={tester} value={tester}>
                        {tester}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>

              <Grid item xs={12} md={4}>
                <FormControl fullWidth size="small" disabled={isSubmitting} variant="outlined">
                  <InputLabel id="business-user-label">Business User</InputLabel>
                  <Select
                    labelId="business-user-label"
                    value={businessUser}
                    label="Business User"
                    onChange={(e) => setBusinessUser(e.target.value)}
                    sx={{ minWidth: 150 }}
                  >
                    <MenuItem value="">
                      <em>None</em>
                    </MenuItem>
                    {usersConfig?.business_users?.map((user: string) => (
                      <MenuItem key={user} value={user}>
                        {user}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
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

      {/* Cancel/Reset Button - Show during processing or if stuck */}
      {jobId && (status === JobStatus.PROCESSING || status === JobStatus.QUEUED) && (
        <Box sx={{ mt: 2 }}>
          <Button
            variant="outlined"
            color="error"
            fullWidth
            onClick={handleReset}
            sx={{ py: 1 }}
          >
            Cancel & Start New Validation
          </Button>
        </Box>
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
