/**
 * ValidationHistory - Page to display validation job history with Today/Weekly/Monthly grouping
 */

import React, { useEffect, useState } from 'react'
import {
  Container,
  Typography,
  Box,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  IconButton,
  Tooltip,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  TextField,
  InputAdornment,
  TablePagination,
  FormControl,
  Select,
  MenuItem,
  InputLabel,
} from '@mui/material'
import DownloadIcon from '@mui/icons-material/Download'
import RefreshIcon from '@mui/icons-material/Refresh'
import ExpandMoreIcon from '@mui/icons-material/ExpandMore'
import SearchIcon from '@mui/icons-material/Search'
import FilterListIcon from '@mui/icons-material/FilterList'
import TableChartIcon from '@mui/icons-material/TableChart'
import DatasetIcon from '@mui/icons-material/Dataset'
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf'
import ArticleIcon from '@mui/icons-material/Article'
import StorageIcon from '@mui/icons-material/Storage'
import AllInclusiveIcon from '@mui/icons-material/AllInclusive'
import DeleteIcon from '@mui/icons-material/Delete'
import ErrorIcon from '@mui/icons-material/Error'
import { validationApi } from '../api/validation'
import { JobHistoryItem } from '../types/api'
import LoadingSpinner from '../components/common/LoadingSpinner'
import ErrorDisplay from '../components/common/ErrorDisplay'

const ValidationHistory: React.FC = () => {
  const [history, setHistory] = useState<JobHistoryItem[]>([])
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<string>('')
  const [filterType, setFilterType] = useState<string>('all')

  // Search states
  const [dailySearch, setDailySearch] = useState<string>('')
  const [weeklySearch, setWeeklySearch] = useState<string>('')
  const [monthlySearch, setMonthlySearch] = useState<string>('')

  // Pagination states
  const [dailyPage, setDailyPage] = useState<number>(0)
  const [weeklyPage, setWeeklyPage] = useState<number>(0)
  const [monthlyPage, setMonthlyPage] = useState<number>(0)
  const [rowsPerPage] = useState<number>(25)

  const fetchHistory = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await validationApi.getJobHistory(1000) // Fetch more for filtering
      setHistory(data)
    } catch (err: any) {
      console.error('Error fetching history:', err)
      setError(err.message || 'Failed to load history')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchHistory()
  }, [])

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'completed':
        return 'success'
      case 'processing':
        return 'info'
      case 'failed':
        return 'error'
      case 'queued':
        return 'default'
      case 'cancelled':
        return 'warning'
      default:
        return 'default'
    }
  }

  const renderStatusChip = (job: JobHistoryItem) => {
    const chip = (
      <Chip
        label={job.status}
        color={getStatusColor(job.status)}
        size="small"
        icon={job.status.toLowerCase() === 'failed' && job.error ? <ErrorIcon sx={{ fontSize: 14 }} /> : undefined}
        sx={{ height: 20, fontSize: '0.7rem' }}
      />
    )

    // If status is failed and there's an error message, wrap in tooltip
    if (job.status.toLowerCase() === 'failed' && job.error) {
      return (
        <Tooltip
          title={
            <Box sx={{ p: 0.5 }}>
              <Typography variant="caption" sx={{ fontWeight: 600, display: 'block', mb: 0.5 }}>
                Failure Reason:
              </Typography>
              <Typography variant="caption" sx={{ display: 'block', whiteSpace: 'pre-wrap' }}>
                {job.error}
              </Typography>
            </Box>
          }
          arrow
          placement="top"
        >
          {chip}
        </Tooltip>
      )
    }

    return chip
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleString()
  }

  const formatTime = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleTimeString()
  }

  const formatDateOnly = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString()
  }

  const getWeekday = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', { weekday: 'long' })
  }

  const getMonth = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })
  }

  const handleDownload = async (jobId: string, filename: string) => {
    try {
      console.log(`📥 Downloading report for job ${jobId}...`)
      const blob = await validationApi.downloadReport(jobId)

      // Check if blob is valid
      if (!blob || blob.size === 0) {
        throw new Error('Report file is empty or not found')
      }

      // Check if the blob is actually an error response (JSON instead of Excel)
      if (blob.type === 'application/json') {
        const text = await blob.text()
        const errorData = JSON.parse(text)
        throw new Error(errorData.detail || 'Server returned an error instead of the report file')
      }

      console.log(`✅ Downloaded blob: ${blob.size} bytes, type: ${blob.type}`)

      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = filename || 'report.xlsx'
      document.body.appendChild(a)
      a.click()

      // Cleanup
      setTimeout(() => {
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      }, 100)

      console.log(`✅ Download initiated: ${filename}`)
    } catch (err: any) {
      console.error('❌ Download error:', err)

      // Try to extract error message from different sources
      let errorMsg = 'Failed to download report'

      if (err.response?.data) {
        if (typeof err.response.data === 'string') {
          errorMsg = err.response.data
        } else if (err.response.data.detail) {
          errorMsg = err.response.data.detail
        }
      } else if (err.message) {
        errorMsg = err.message
      }

      setError(`Download failed: ${errorMsg}`)
    }
  }

  const handleDelete = async (jobId: string, filename: string) => {
    if (!window.confirm(`Are you sure you want to delete this validation?\n\n${filename || jobId}`)) {
      return
    }

    try {
      await validationApi.cancelJob(jobId)
      // Refresh history after deletion
      await fetchHistory()
      console.log(`✅ Deleted job: ${jobId}`)
    } catch (err: any) {
      console.error('❌ Delete error:', err)
      const errorMsg = err.response?.data?.detail || err.message || 'Failed to delete job'
      setError(`Delete failed: ${errorMsg}`)
    }
  }

  // Filter by type
  const filterByType = (jobs: JobHistoryItem[]) => {
    if (filterType === 'all') return jobs
    return jobs.filter((job) => {
      const type = job.validation_type?.toLowerCase() || ''
      if (filterType === 'excel') return type.includes('excel')
      if (filterType === 'csv') return type.includes('csv')
      if (filterType === 'pdf') return type.includes('pdf')
      if (filterType === 'database') return type.includes('database')
      return true
    })
  }

  const filteredHistory = filterByType(history)

  // Group jobs by time period
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const weekAgo = new Date(today.getTime() - 7 * 24 * 60 * 60 * 1000)
  const monthAgo = new Date(today.getTime() - 30 * 24 * 60 * 60 * 1000)

  const dailyJobs = filteredHistory.filter((job) => new Date(job.created_at) >= today)
  const weeklyJobs = filteredHistory.filter((job) => new Date(job.created_at) >= weekAgo)
  const monthlyJobs = filteredHistory.filter((job) => new Date(job.created_at) >= monthAgo)

  // Search filter function
  const searchJobs = (jobs: JobHistoryItem[], searchTerm: string) => {
    if (!searchTerm.trim()) return jobs
    const term = searchTerm.toLowerCase()
    return jobs.filter((job) =>
      job.source_filename?.toLowerCase().includes(term) ||
      job.target_filename?.toLowerCase().includes(term) ||
      job.validation_type?.toLowerCase().includes(term)
    )
  }

  // Get paginated data
  const getPaginatedData = (jobs: JobHistoryItem[], page: number) => {
    const startIndex = page * rowsPerPage
    return jobs.slice(startIndex, startIndex + rowsPerPage)
  }

  // Apply search and get counts
  const dailyFiltered = searchJobs(dailyJobs, dailySearch)
  const weeklyFiltered = searchJobs(weeklyJobs, weeklySearch)
  const monthlyFiltered = searchJobs(monthlyJobs, monthlySearch)

  // Get paginated results
  const dailyPaginated = getPaginatedData(dailyFiltered, dailyPage)
  const weeklyPaginated = getPaginatedData(weeklyFiltered, weeklyPage)
  const monthlyPaginated = getPaginatedData(monthlyFiltered, monthlyPage)

  if (loading) {
    return (
      <Container maxWidth="lg" sx={{ py: 3 }}>
        <LoadingSpinner message="Loading history..." />
      </Container>
    )
  }

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      {/* Header */}
      <Box sx={{ mb: 3, display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: 2 }}>
        <Box sx={{ flexGrow: 1 }}>
          <Typography variant="h4" gutterBottom sx={{ fontWeight: 700, mb: 0.5 }}>
            Validation History
          </Typography>
          <Typography variant="body2" color="text.secondary">
            View all validation jobs grouped by time period
          </Typography>
        </Box>
        <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
          <FormControl sx={{ minWidth: 220 }} size="small">
            <InputLabel id="filter-type-label">Filter by Type</InputLabel>
            <Select
              labelId="filter-type-label"
              value={filterType}
              label="Filter by Type"
              onChange={(e) => {
                setFilterType(e.target.value)
                setDailyPage(0)
                setWeeklyPage(0)
                setMonthlyPage(0)
              }}
              startAdornment={<FilterListIcon sx={{ ml: 1, mr: -0.5, fontSize: 20, color: 'action.active' }} />}
            >
              <MenuItem value="all">
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <AllInclusiveIcon sx={{ fontSize: 20, color: '#6366f1' }} />
                  <span>All Types</span>
                </Box>
              </MenuItem>
              <MenuItem value="excel">
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <TableChartIcon sx={{ fontSize: 20, color: '#10b981' }} />
                  <span>Excel</span>
                </Box>
              </MenuItem>
              <MenuItem value="csv">
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <DatasetIcon sx={{ fontSize: 20, color: '#14b8a6' }} />
                  <span>CSV</span>
                </Box>
              </MenuItem>
              <MenuItem value="pdf">
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <PictureAsPdfIcon sx={{ fontSize: 20, color: '#f59e0b' }} />
                  <span>PDF</span>
                </Box>
              </MenuItem>
              <MenuItem value="database">
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <StorageIcon sx={{ fontSize: 20, color: '#8b5cf6' }} />
                  <span>Database</span>
                </Box>
              </MenuItem>
            </Select>
          </FormControl>
          <IconButton onClick={fetchHistory} color="primary">
            <RefreshIcon />
          </IconButton>
        </Box>
      </Box>

      {error && (
        <Box sx={{ mb: 2 }}>
          <ErrorDisplay error={error} />
        </Box>
      )}

      {history.length === 0 ? (
        <Paper
          elevation={0}
          sx={{
            p: 4,
            textAlign: 'center',
            border: '1px solid',
            borderColor: 'divider',
            borderRadius: 2,
          }}
        >
          <Typography variant="body1" color="text.secondary">
            No validation history found. Start a validation to see results here.
          </Typography>
        </Paper>
      ) : (
        <Box>
          {/* Today's Jobs */}
          <Accordion defaultExpanded sx={{ mb: 2, borderRadius: 2, '&:before': { display: 'none' } }}>
            <AccordionSummary
              expandIcon={<ExpandMoreIcon />}
              sx={{
                background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(5, 150, 105, 0.1) 100%)',
                borderLeft: '4px solid #10b981',
              }}
            >
              <Typography variant="subtitle1" sx={{ fontWeight: 600, fontSize: '0.95rem', color: '#047857' }}>
                📅 Today's Validations ({dailyFiltered.length})
              </Typography>
            </AccordionSummary>
            <AccordionDetails sx={{ p: 2 }}>
              {dailyJobs.length > 0 ? (
                <>
                {/* Search Box */}
                <TextField
                  size="small"
                  placeholder="Search by filename or type..."
                  value={dailySearch}
                  onChange={(e) => {
                    setDailySearch(e.target.value)
                    setDailyPage(0)
                  }}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <SearchIcon sx={{ fontSize: 20 }} />
                      </InputAdornment>
                    ),
                  }}
                  sx={{ mb: 2, width: '100%', maxWidth: 400 }}
                />
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow sx={{ bgcolor: 'background.default' }}>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Time</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Type</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Source File</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Target File</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Category</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Developer</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Tester</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Status</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }} align="right">Match %</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem', minWidth: 100 }} align="center">Actions</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {dailyPaginated.map((job) => (
                        <TableRow key={job.job_id} hover>
                          <TableCell sx={{ fontSize: '0.75rem' }}>{formatTime(job.created_at)}</TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>
                            <Chip label={job.validation_type} size="small" sx={{ height: 20, fontSize: '0.7rem' }} />
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', maxWidth: 150, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {job.source_filename || 'N/A'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', maxWidth: 150, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {job.target_filename || 'N/A'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', fontStyle: job.metadata?.category ? 'normal' : 'italic', color: job.metadata?.category ? 'text.primary' : 'text.disabled' }}>
                            {job.metadata?.category || '-'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', fontStyle: job.metadata?.developer ? 'normal' : 'italic', color: job.metadata?.developer ? 'text.primary' : 'text.disabled' }}>
                            {job.metadata?.developer || '-'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', fontStyle: job.metadata?.qa ? 'normal' : 'italic', color: job.metadata?.qa ? 'text.primary' : 'text.disabled' }}>
                            {job.metadata?.qa || '-'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>
                            {renderStatusChip(job)}
                          </TableCell>
                          <TableCell align="right" sx={{ fontSize: '0.75rem' }}>
                            {job.match_percentage !== null && job.match_percentage !== undefined ? `${job.match_percentage.toFixed(1)}%` : '-'}
                          </TableCell>
                          <TableCell align="center">
                            <Box sx={{ display: 'flex', gap: 0.5, justifyContent: 'center' }}>
                              {job.status === 'completed' && job.report_filename && (
                                <Tooltip title="Download Report">
                                  <IconButton size="small" onClick={() => handleDownload(job.job_id, job.report_filename!)} color="primary">
                                    <DownloadIcon sx={{ fontSize: 18 }} />
                                  </IconButton>
                                </Tooltip>
                              )}
                              <Tooltip title="Delete Job">
                                <IconButton size="small" onClick={() => handleDelete(job.job_id, job.source_filename || job.job_id)} color="error">
                                  <DeleteIcon sx={{ fontSize: 18 }} />
                                </IconButton>
                              </Tooltip>
                            </Box>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
                {/* Pagination */}
                {dailyFiltered.length > rowsPerPage && (
                  <TablePagination
                    component="div"
                    count={dailyFiltered.length}
                    page={dailyPage}
                    onPageChange={(_, newPage) => setDailyPage(newPage)}
                    rowsPerPage={rowsPerPage}
                    rowsPerPageOptions={[25]}
                    sx={{ borderTop: '1px solid', borderColor: 'divider' }}
                  />
                )}
                </>
              ) : (
                <Box sx={{ p: 3, textAlign: 'center', color: 'text.secondary' }}>
                  <Typography variant="body2">No files tested today</Typography>
                </Box>
              )}
            </AccordionDetails>
          </Accordion>

          {/* Weekly Jobs */}
          <Accordion sx={{ mb: 2, borderRadius: 2, '&:before': { display: 'none' } }}>
            <AccordionSummary
              expandIcon={<ExpandMoreIcon />}
              sx={{
                background: 'linear-gradient(135deg, rgba(139, 92, 246, 0.15) 0%, rgba(124, 58, 237, 0.1) 100%)',
                borderLeft: '4px solid #8b5cf6',
              }}
            >
              <Typography variant="subtitle1" sx={{ fontWeight: 600, fontSize: '0.95rem', color: '#6d28d9' }}>
                📅 This Week's Validations ({weeklyFiltered.length})
              </Typography>
            </AccordionSummary>
            <AccordionDetails sx={{ p: 2 }}>
              {weeklyJobs.length > 0 ? (
                <>
                {/* Search Box */}
                <TextField
                  size="small"
                  placeholder="Search by filename or type..."
                  value={weeklySearch}
                  onChange={(e) => {
                    setWeeklySearch(e.target.value)
                    setWeeklyPage(0)
                  }}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <SearchIcon sx={{ fontSize: 20 }} />
                      </InputAdornment>
                    ),
                  }}
                  sx={{ mb: 2, width: '100%', maxWidth: 400 }}
                />
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow sx={{ bgcolor: 'background.default' }}>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Weekday</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Date</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Time</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Type</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Source File</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Target File</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Category</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Developer</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Tester</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Status</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }} align="right">Match %</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem', minWidth: 100 }} align="center">Actions</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {weeklyPaginated.map((job) => (
                        <TableRow key={job.job_id} hover>
                          <TableCell sx={{ fontSize: '0.75rem' }}>{getWeekday(job.created_at)}</TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>{formatDateOnly(job.created_at)}</TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>{formatTime(job.created_at)}</TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>
                            <Chip label={job.validation_type} size="small" sx={{ height: 20, fontSize: '0.7rem' }} />
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', maxWidth: 150, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {job.source_filename || 'N/A'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', maxWidth: 150, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {job.target_filename || 'N/A'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', fontStyle: job.metadata?.category ? 'normal' : 'italic', color: job.metadata?.category ? 'text.primary' : 'text.disabled' }}>
                            {job.metadata?.category || '-'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', fontStyle: job.metadata?.developer ? 'normal' : 'italic', color: job.metadata?.developer ? 'text.primary' : 'text.disabled' }}>
                            {job.metadata?.developer || '-'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', fontStyle: job.metadata?.qa ? 'normal' : 'italic', color: job.metadata?.qa ? 'text.primary' : 'text.disabled' }}>
                            {job.metadata?.qa || '-'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>
                            {renderStatusChip(job)}
                          </TableCell>
                          <TableCell align="right" sx={{ fontSize: '0.75rem' }}>
                            {job.match_percentage !== null && job.match_percentage !== undefined ? `${job.match_percentage.toFixed(1)}%` : '-'}
                          </TableCell>
                          <TableCell align="center">
                            <Box sx={{ display: 'flex', gap: 0.5, justifyContent: 'center' }}>
                              {job.status === 'completed' && job.report_filename && (
                                <Tooltip title="Download Report">
                                  <IconButton size="small" onClick={() => handleDownload(job.job_id, job.report_filename!)} color="primary">
                                    <DownloadIcon sx={{ fontSize: 18 }} />
                                  </IconButton>
                                </Tooltip>
                              )}
                              <Tooltip title="Delete Job">
                                <IconButton size="small" onClick={() => handleDelete(job.job_id, job.source_filename || job.job_id)} color="error">
                                  <DeleteIcon sx={{ fontSize: 18 }} />
                                </IconButton>
                              </Tooltip>
                            </Box>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
                {/* Pagination */}
                {weeklyFiltered.length > rowsPerPage && (
                  <TablePagination
                    component="div"
                    count={weeklyFiltered.length}
                    page={weeklyPage}
                    onPageChange={(_, newPage) => setWeeklyPage(newPage)}
                    rowsPerPage={rowsPerPage}
                    rowsPerPageOptions={[25]}
                    sx={{ borderTop: '1px solid', borderColor: 'divider' }}
                  />
                )}
                </>
              ) : (
                <Box sx={{ p: 3, textAlign: 'center', color: 'text.secondary' }}>
                  <Typography variant="body2">No files tested this week</Typography>
                </Box>
              )}
            </AccordionDetails>
          </Accordion>

          {/* Monthly Jobs */}
          <Accordion sx={{ mb: 2, borderRadius: 2, '&:before': { display: 'none' } }}>
            <AccordionSummary
              expandIcon={<ExpandMoreIcon />}
              sx={{
                background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(37, 99, 235, 0.1) 100%)',
                borderLeft: '4px solid #3b82f6',
              }}
            >
              <Typography variant="subtitle1" sx={{ fontWeight: 600, fontSize: '0.95rem', color: '#1d4ed8' }}>
                📅 This Month's Validations ({monthlyFiltered.length})
              </Typography>
            </AccordionSummary>
            <AccordionDetails sx={{ p: 2 }}>
              {monthlyJobs.length > 0 ? (
                <>
                {/* Search Box */}
                <TextField
                  size="small"
                  placeholder="Search by filename or type..."
                  value={monthlySearch}
                  onChange={(e) => {
                    setMonthlySearch(e.target.value)
                    setMonthlyPage(0)
                  }}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <SearchIcon sx={{ fontSize: 20 }} />
                      </InputAdornment>
                    ),
                  }}
                  sx={{ mb: 2, width: '100%', maxWidth: 400 }}
                />
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow sx={{ bgcolor: 'background.default' }}>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Month</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Date</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Weekday</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Time</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Type</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Source File</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Target File</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Category</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Developer</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Tester</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Status</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }} align="right">Match %</TableCell>
                        <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem', minWidth: 100 }} align="center">Actions</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {monthlyPaginated.map((job) => (
                        <TableRow key={job.job_id} hover>
                          <TableCell sx={{ fontSize: '0.75rem' }}>{getMonth(job.created_at)}</TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>{formatDateOnly(job.created_at)}</TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>{getWeekday(job.created_at)}</TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>{formatTime(job.created_at)}</TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>
                            <Chip label={job.validation_type} size="small" sx={{ height: 20, fontSize: '0.7rem' }} />
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', maxWidth: 150, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {job.source_filename || 'N/A'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', maxWidth: 150, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {job.target_filename || 'N/A'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', fontStyle: job.metadata?.category ? 'normal' : 'italic', color: job.metadata?.category ? 'text.primary' : 'text.disabled' }}>
                            {job.metadata?.category || '-'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', fontStyle: job.metadata?.developer ? 'normal' : 'italic', color: job.metadata?.developer ? 'text.primary' : 'text.disabled' }}>
                            {job.metadata?.developer || '-'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem', fontStyle: job.metadata?.qa ? 'normal' : 'italic', color: job.metadata?.qa ? 'text.primary' : 'text.disabled' }}>
                            {job.metadata?.qa || '-'}
                          </TableCell>
                          <TableCell sx={{ fontSize: '0.75rem' }}>
                            {renderStatusChip(job)}
                          </TableCell>
                          <TableCell align="right" sx={{ fontSize: '0.75rem' }}>
                            {job.match_percentage !== null && job.match_percentage !== undefined ? `${job.match_percentage.toFixed(1)}%` : '-'}
                          </TableCell>
                          <TableCell align="center">
                            <Box sx={{ display: 'flex', gap: 0.5, justifyContent: 'center' }}>
                              {job.status === 'completed' && job.report_filename && (
                                <Tooltip title="Download Report">
                                  <IconButton size="small" onClick={() => handleDownload(job.job_id, job.report_filename!)} color="primary">
                                    <DownloadIcon sx={{ fontSize: 18 }} />
                                  </IconButton>
                                </Tooltip>
                              )}
                              <Tooltip title="Delete Job">
                                <IconButton size="small" onClick={() => handleDelete(job.job_id, job.source_filename || job.job_id)} color="error">
                                  <DeleteIcon sx={{ fontSize: 18 }} />
                                </IconButton>
                              </Tooltip>
                            </Box>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
                {/* Pagination */}
                {monthlyFiltered.length > rowsPerPage && (
                  <TablePagination
                    component="div"
                    count={monthlyFiltered.length}
                    page={monthlyPage}
                    onPageChange={(_, newPage) => setMonthlyPage(newPage)}
                    rowsPerPage={rowsPerPage}
                    rowsPerPageOptions={[25]}
                    sx={{ borderTop: '1px solid', borderColor: 'divider' }}
                  />
                )}
                </>
              ) : (
                <Box sx={{ p: 3, textAlign: 'center', color: 'text.secondary' }}>
                  <Typography variant="body2">No files tested this month</Typography>
                </Box>
              )}
            </AccordionDetails>
          </Accordion>
        </Box>
      )}
    </Container>
  )
}

export default ValidationHistory
