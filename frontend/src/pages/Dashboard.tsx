/**
 * Dashboard - Home page with overview
 */

import React, { useEffect, useState } from 'react'
import {
  Container,
  Typography,
  Grid,
  Box,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  FormControl,
  Select,
  MenuItem,
  InputLabel,
  TextField,
  InputAdornment,
  TablePagination,
  IconButton,
  Tooltip,
} from '@mui/material'
import ExpandMoreIcon from '@mui/icons-material/ExpandMore'
import TrendingUpIcon from '@mui/icons-material/TrendingUp'
import FilterListIcon from '@mui/icons-material/FilterList'
import TableChartIcon from '@mui/icons-material/TableChart'
import DatasetIcon from '@mui/icons-material/Dataset'
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf'
import ArticleIcon from '@mui/icons-material/Article'
import StorageIcon from '@mui/icons-material/Storage'
import AllInclusiveIcon from '@mui/icons-material/AllInclusive'
import SearchIcon from '@mui/icons-material/Search'
import DownloadIcon from '@mui/icons-material/Download'
import { validationApi } from '../api/validation'

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<any>(null)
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

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await validationApi.getStatistics()
        setStats(data)
      } catch (err) {
        console.error('Error fetching statistics:', err)
      }
    }
    fetchStats()
  }, [])

  const handleDownload = async (jobId: string, filename: string) => {
    try {
      console.log(`Downloading report for job ${jobId}...`)
      const blob = await validationApi.downloadReport(jobId)

      if (!blob || blob.size === 0) {
        throw new Error('Report file is empty or not found')
      }

      if (blob.type === 'application/json') {
        const text = await blob.text()
        const errorData = JSON.parse(text)
        throw new Error(errorData.detail || 'Server returned an error instead of the report file')
      }

      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = filename || 'report.xlsx'
      document.body.appendChild(a)
      a.click()

      setTimeout(() => {
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      }, 100)

      console.log(`Download initiated: ${filename}`)
    } catch (err: any) {
      console.error('Download error:', err)
      alert(`Download failed: ${err.message || 'Unknown error'}`)
    }
  }

  // Filter statistics based on selected type
  const getFilteredStats = () => {
    if (!stats) {
      // Return default empty stats if no data loaded yet
      return {
        daily: { files: 0, jobs: 0, success: 0, failed: 0, details: [] },
        weekly: { files: 0, jobs: 0, success: 0, failed: 0, details: [] },
        monthly: { files: 0, jobs: 0, success: 0, failed: 0, details: [] },
        total: { files: 0, jobs: 0, success: 0, failed: 0 },
        by_type: {},
      }
    }

    if (filterType === 'all') return stats

    const filterByType = (details: any[]) => {
      if (!details || !Array.isArray(details)) return []
      return details.filter((job: any) => {
        if (filterType === 'excel') return job.type.includes('excel')
        if (filterType === 'csv') return job.type.includes('csv')
        return true
      })
    }

    const calculateMetrics = (details: any[]) => {
      if (!details || details.length === 0) {
        return { files: 0, jobs: 0, success: 0, failed: 0, details: [] }
      }
      const files = details.reduce((sum, job) => sum + (job.files_count || 0), 0)
      const jobs = details.length
      const success = details.filter((job) => job.status === 'completed').length
      const failed = details.filter((job) => job.status === 'failed').length
      return { files, jobs, success, failed, details }
    }

    // Calculate total from all filtered data (combine daily + weekly + monthly unique jobs)
    const allFilteredJobs = [
      ...filterByType(stats.daily?.details || []),
      ...filterByType(stats.weekly?.details || []),
      ...filterByType(stats.monthly?.details || []),
    ]

    // Remove duplicates by job_id
    const uniqueJobs = Array.from(new Map(allFilteredJobs.map(job => [job.job_id, job])).values())
    const totalMetrics = calculateMetrics(uniqueJobs)

    return {
      daily: calculateMetrics(filterByType(stats.daily?.details || [])),
      weekly: calculateMetrics(filterByType(stats.weekly?.details || [])),
      monthly: calculateMetrics(filterByType(stats.monthly?.details || [])),
      total: totalMetrics, // Calculate from filtered data
      by_type: stats.by_type || {},
    }
  }

  const filteredStats = getFilteredStats()

  // Search filter function
  const searchJobs = (jobs: any[], searchTerm: string) => {
    if (!searchTerm.trim()) return jobs
    const term = searchTerm.toLowerCase()
    return jobs.filter((job: any) =>
      job.source_file?.toLowerCase().includes(term) ||
      job.target_file?.toLowerCase().includes(term) ||
      job.type?.toLowerCase().includes(term)
    )
  }

  // Get paginated data
  const getPaginatedData = (jobs: any[], page: number) => {
    const startIndex = page * rowsPerPage
    return jobs.slice(startIndex, startIndex + rowsPerPage)
  }

  // Apply search and get counts
  const dailyFiltered = searchJobs(filteredStats?.daily?.details || [], dailySearch)
  const weeklyFiltered = searchJobs(filteredStats?.weekly?.details || [], weeklySearch)
  const monthlyFiltered = searchJobs(filteredStats?.monthly?.details || [], monthlySearch)

  // Get paginated results
  const dailyPaginated = getPaginatedData(dailyFiltered, dailyPage)
  const weeklyPaginated = getPaginatedData(weeklyFiltered, weeklyPage)
  const monthlyPaginated = getPaginatedData(monthlyFiltered, monthlyPage)

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      {/* Hero Section with Filter */}
      <Box sx={{ mb: 4, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <Box sx={{ flexGrow: 1 }}>
          <Typography variant="h4" gutterBottom sx={{ fontWeight: 700, mb: 1 }}>
            Reports Dashboard
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ maxWidth: 700 }}>
            Real-time metrics and validation history for all file comparison operations
          </Typography>
        </Box>
        <FormControl sx={{ minWidth: 220 }} size="small">
          <InputLabel id="filter-type-label">Filter by Type</InputLabel>
          <Select
            labelId="filter-type-label"
            value={filterType}
            label="Filter by Type"
            onChange={(e) => setFilterType(e.target.value)}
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
          </Select>
        </FormControl>
      </Box>

      {/* KPI Statistics */}
      {filteredStats && (
        <Box sx={{ mb: 4 }}>
          <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 2, fontSize: '1rem' }}>
            📊 Validation Metrics
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6} md={3}>
              <Paper
                elevation={0}
                sx={{
                  p: 2.5,
                  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  color: 'white',
                  borderRadius: 2,
                }}
              >
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="caption" sx={{ fontSize: '0.75rem', opacity: 0.9 }}>
                    Today
                  </Typography>
                  <TrendingUpIcon sx={{ fontSize: 20, opacity: 0.9 }} />
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 700, mb: 0.5 }}>
                  {filteredStats.daily.files}
                </Typography>
                <Typography variant="caption" sx={{ fontSize: '0.75rem', opacity: 0.9 }}>
                  Files Tested
                </Typography>
                <Box sx={{ mt: 1, display: 'flex', gap: 2 }}>
                  <Typography variant="caption" sx={{ fontSize: '0.7rem' }}>
                    ✓ {filteredStats.daily.success}
                  </Typography>
                  <Typography variant="caption" sx={{ fontSize: '0.7rem' }}>
                    ✗ {filteredStats.daily.failed}
                  </Typography>
                </Box>
              </Paper>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Paper
                elevation={0}
                sx={{
                  p: 2.5,
                  background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
                  color: 'white',
                  borderRadius: 2,
                }}
              >
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="caption" sx={{ fontSize: '0.75rem', opacity: 0.9 }}>
                    This Week
                  </Typography>
                  <TrendingUpIcon sx={{ fontSize: 20, opacity: 0.9 }} />
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 700, mb: 0.5 }}>
                  {filteredStats.weekly.files}
                </Typography>
                <Typography variant="caption" sx={{ fontSize: '0.75rem', opacity: 0.9 }}>
                  Files Tested
                </Typography>
                <Box sx={{ mt: 1, display: 'flex', gap: 2 }}>
                  <Typography variant="caption" sx={{ fontSize: '0.7rem' }}>
                    ✓ {filteredStats.weekly.success}
                  </Typography>
                  <Typography variant="caption" sx={{ fontSize: '0.7rem' }}>
                    ✗ {filteredStats.weekly.failed}
                  </Typography>
                </Box>
              </Paper>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Paper
                elevation={0}
                sx={{
                  p: 2.5,
                  background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
                  color: 'white',
                  borderRadius: 2,
                }}
              >
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="caption" sx={{ fontSize: '0.75rem', opacity: 0.9 }}>
                    This Month
                  </Typography>
                  <TrendingUpIcon sx={{ fontSize: 20, opacity: 0.9 }} />
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 700, mb: 0.5 }}>
                  {filteredStats.monthly.files}
                </Typography>
                <Typography variant="caption" sx={{ fontSize: '0.75rem', opacity: 0.9 }}>
                  Files Tested
                </Typography>
                <Box sx={{ mt: 1, display: 'flex', gap: 2 }}>
                  <Typography variant="caption" sx={{ fontSize: '0.7rem' }}>
                    ✓ {filteredStats.monthly.success}
                  </Typography>
                  <Typography variant="caption" sx={{ fontSize: '0.7rem' }}>
                    ✗ {filteredStats.monthly.failed}
                  </Typography>
                </Box>
              </Paper>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Paper
                elevation={0}
                sx={{
                  p: 2.5,
                  background: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
                  color: 'white',
                  borderRadius: 2,
                }}
              >
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="caption" sx={{ fontSize: '0.75rem', opacity: 0.9 }}>
                    All Time
                  </Typography>
                  <TrendingUpIcon sx={{ fontSize: 20, opacity: 0.9 }} />
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 700, mb: 0.5 }}>
                  {filteredStats.total.files}
                </Typography>
                <Typography variant="caption" sx={{ fontSize: '0.75rem', opacity: 0.9 }}>
                  Files Tested
                </Typography>
                <Box sx={{ mt: 1, display: 'flex', gap: 2 }}>
                  <Typography variant="caption" sx={{ fontSize: '0.7rem' }}>
                    ✓ {filteredStats.total.success}
                  </Typography>
                  <Typography variant="caption" sx={{ fontSize: '0.7rem' }}>
                    ✗ {filteredStats.total.failed}
                  </Typography>
                </Box>
              </Paper>
            </Grid>
          </Grid>

          {/* Validation Type Breakdown */}
          {filteredStats && filteredStats.by_type && (
            <Box sx={{ mt: 3 }}>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 2, fontSize: '1rem' }}>
                📋 Validation Types
              </Typography>
              <Grid container spacing={2}>
                {filteredStats.by_type['excel-single'] > 0 && (
                  <Grid item xs={6} sm={4} md={2}>
                    <Paper elevation={0} sx={{ p: 2, textAlign: 'center', border: '1px solid', borderColor: 'divider' }}>
                      <TableChartIcon color="primary" sx={{ fontSize: 32, mb: 1 }} />
                      <Typography variant="h5" sx={{ fontWeight: 600 }}>{filteredStats.by_type['excel-single']}</Typography>
                      <Typography variant="caption" color="text.secondary">Excel Single</Typography>
                    </Paper>
                  </Grid>
                )}
                {filteredStats.by_type['csv-single'] > 0 && (
                  <Grid item xs={6} sm={4} md={2}>
                    <Paper elevation={0} sx={{ p: 2, textAlign: 'center', border: '1px solid', borderColor: 'divider' }}>
                      <DatasetIcon color="success" sx={{ fontSize: 32, mb: 1 }} />
                      <Typography variant="h5" sx={{ fontWeight: 600 }}>{filteredStats.by_type['csv-single']}</Typography>
                      <Typography variant="caption" color="text.secondary">CSV Single</Typography>
                    </Paper>
                  </Grid>
                )}
                {filteredStats.by_type['excel-batch'] > 0 && (
                  <Grid item xs={6} sm={4} md={2}>
                    <Paper elevation={0} sx={{ p: 2, textAlign: 'center', border: '1px solid', borderColor: 'divider' }}>
                      <AllInclusiveIcon color="secondary" sx={{ fontSize: 32, mb: 1 }} />
                      <Typography variant="h5" sx={{ fontWeight: 600 }}>{filteredStats.by_type['excel-batch']}</Typography>
                      <Typography variant="caption" color="text.secondary">Excel Batch</Typography>
                    </Paper>
                  </Grid>
                )}
                {filteredStats.by_type['csv-batch'] > 0 && (
                  <Grid item xs={6} sm={4} md={2}>
                    <Paper elevation={0} sx={{ p: 2, textAlign: 'center', border: '1px solid', borderColor: 'divider' }}>
                      <AllInclusiveIcon color="warning" sx={{ fontSize: 32, mb: 1 }} />
                      <Typography variant="h5" sx={{ fontWeight: 600 }}>{filteredStats.by_type['csv-batch']}</Typography>
                      <Typography variant="caption" color="text.secondary">CSV Batch</Typography>
                    </Paper>
                  </Grid>
                )}
              </Grid>
            </Box>
          )}

          {/* Detailed Tables */}
          <Box sx={{ mt: 3 }}>
            {/* Daily Details */}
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
                {filteredStats.daily.details && filteredStats.daily.details.length > 0 ? (
                  <>
                  {/* Search Box */}
                  <TextField
                    size="small"
                    placeholder="Search by filename or type..."
                    value={dailySearch}
                    onChange={(e) => {
                      setDailySearch(e.target.value)
                      setDailyPage(0) // Reset to first page on search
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
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Source File</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Target File</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Type</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Category</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Developer</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Tester</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Status</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem', minWidth: 100 }} align="center">Actions</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {dailyPaginated.map((job: any) => (
                          <TableRow key={job.job_id} hover>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.time}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.source_file}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.target_file}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>
                              <Chip label={job.type} size="small" sx={{ height: 20, fontSize: '0.7rem' }} />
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
                              <Chip
                                label={job.status}
                                size="small"
                                color={job.status === 'completed' ? 'success' : 'error'}
                                sx={{ height: 20, fontSize: '0.7rem' }}
                              />
                            </TableCell>
                            <TableCell align="center">
                              <Box sx={{ display: 'flex', gap: 0.5, justifyContent: 'center' }}>
                                {job.status === 'completed' && job.report_filename && (
                                  <Tooltip title="Download Report">
                                    <IconButton size="small" onClick={() => handleDownload(job.job_id, job.report_filename)} color="primary">
                                      <DownloadIcon sx={{ fontSize: 18 }} />
                                    </IconButton>
                                  </Tooltip>
                                )}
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

            {/* Weekly Details */}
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
                {filteredStats.weekly.details && filteredStats.weekly.details.length > 0 ? (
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
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Source File</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Target File</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Type</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Category</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Developer</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Tester</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Status</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem', minWidth: 100 }} align="center">Actions</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {weeklyPaginated.map((job: any) => (
                          <TableRow key={job.job_id} hover>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.weekday}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.date}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.time}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.source_file}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.target_file}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>
                              <Chip label={job.type} size="small" sx={{ height: 20, fontSize: '0.7rem' }} />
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
                              <Chip
                                label={job.status}
                                size="small"
                                color={job.status === 'completed' ? 'success' : 'error'}
                                sx={{ height: 20, fontSize: '0.7rem' }}
                              />
                            </TableCell>
                            <TableCell align="center">
                              <Box sx={{ display: 'flex', gap: 0.5, justifyContent: 'center' }}>
                                {job.status === 'completed' && job.report_filename && (
                                  <Tooltip title="Download Report">
                                    <IconButton size="small" onClick={() => handleDownload(job.job_id, job.report_filename)} color="primary">
                                      <DownloadIcon sx={{ fontSize: 18 }} />
                                    </IconButton>
                                  </Tooltip>
                                )}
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

            {/* Monthly Details */}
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
                {filteredStats.monthly.details && filteredStats.monthly.details.length > 0 ? (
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
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Source File</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Target File</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Type</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Category</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Developer</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Tester</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem' }}>Status</TableCell>
                          <TableCell sx={{ fontWeight: 600, fontSize: '0.8rem', minWidth: 100 }} align="center">Actions</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {monthlyPaginated.map((job: any) => (
                          <TableRow key={job.job_id} hover>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.month}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.date}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.weekday}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.time}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.source_file}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>{job.target_file}</TableCell>
                            <TableCell sx={{ fontSize: '0.75rem' }}>
                              <Chip label={job.type} size="small" sx={{ height: 20, fontSize: '0.7rem' }} />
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
                              <Chip
                                label={job.status}
                                size="small"
                                color={job.status === 'completed' ? 'success' : 'error'}
                                sx={{ height: 20, fontSize: '0.7rem' }}
                              />
                            </TableCell>
                            <TableCell align="center">
                              <Box sx={{ display: 'flex', gap: 0.5, justifyContent: 'center' }}>
                                {job.status === 'completed' && job.report_filename && (
                                  <Tooltip title="Download Report">
                                    <IconButton size="small" onClick={() => handleDownload(job.job_id, job.report_filename)} color="primary">
                                      <DownloadIcon sx={{ fontSize: 18 }} />
                                    </IconButton>
                                  </Tooltip>
                                )}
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
        </Box>
      )}
    </Container>
  )
}

export default Dashboard
