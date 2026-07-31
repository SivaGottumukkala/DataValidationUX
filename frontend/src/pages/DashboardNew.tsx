/**
 * Dashboard - Premium Classy Design
 * Modern, elegant, professional look with smooth animations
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
  Card,
  CardContent,
  FormControl,
  Select,
  MenuItem,
  InputLabel,
  TextField,
  InputAdornment,
  TablePagination,
  Avatar,
  Divider,
  IconButton,
  Tooltip,
  LinearProgress,
  alpha,
} from '@mui/material'
import {
  TrendingUp,
  TrendingDown,
  FilterList,
  TableChart,
  Dataset,
  AllInclusive,
  Search,
  CalendarToday,
  CheckCircle,
  Error,
  Refresh,
  Speed,
  BarChart,
} from '@mui/icons-material'
import { validationApi } from '../api/validation'
import { keyframes } from '@emotion/react'

// Elegant animations
const fadeInUp = keyframes`
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
`

const shimmer = keyframes`
  0% { background-position: -1000px 0; }
  100% { background-position: 1000px 0; }
`

// Premium color palette
const colors = {
  primary: '#1e40af',
  success: '#059669',
  danger: '#dc2626',
  warning: '#d97706',
  purple: '#7c3aed',
  blue: '#0284c7',
  background: '#f8fafc',
  cardBg: '#ffffff',
}

// Premium KPI Card Component
interface StatCardProps {
  title: string
  value: number
  subtitle: string
  icon: React.ReactNode
  gradient: string
  trend?: number
  delay?: number
}

const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  subtitle,
  icon,
  gradient,
  trend,
  delay = 0,
}) => {
  const [hovered, setHovered] = useState(false)

  return (
    <Card
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      sx={{
        height: '100%',
        background: `linear-gradient(135deg, ${gradient})`,
        color: 'white',
        borderRadius: 3,
        position: 'relative',
        overflow: 'hidden',
        transition: 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)',
        transform: hovered ? 'translateY(-8px) scale(1.02)' : 'translateY(0) scale(1)',
        boxShadow: hovered
          ? '0 20px 40px rgba(0,0,0,0.15)'
          : '0 4px 12px rgba(0,0,0,0.08)',
        animation: `${fadeInUp} 0.6s ease-out ${delay}s both`,
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: '-100%',
          width: '200%',
          height: '100%',
          background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent)',
          animation: hovered ? `${shimmer} 2s infinite` : 'none',
        },
      }}
    >
      <CardContent sx={{ position: 'relative', zIndex: 1, p: 3 }}>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={2}>
          <Box flex={1}>
            <Typography
              variant="body2"
              sx={{
                opacity: 0.9,
                fontWeight: 600,
                fontSize: '0.8rem',
                textTransform: 'uppercase',
                letterSpacing: '1px',
                mb: 1,
              }}
            >
              {title}
            </Typography>
            <Typography
              variant="h3"
              sx={{
                fontWeight: 700,
                fontSize: '2.5rem',
                lineHeight: 1,
                mb: 0.5,
              }}
            >
              {value}
            </Typography>
            <Typography
              variant="caption"
              sx={{
                opacity: 0.85,
                fontSize: '0.75rem',
                fontWeight: 500,
              }}
            >
              {subtitle}
            </Typography>
          </Box>
          <Avatar
            sx={{
              bgcolor: 'rgba(255,255,255,0.2)',
              backdropFilter: 'blur(10px)',
              width: 56,
              height: 56,
            }}
          >
            {icon}
          </Avatar>
        </Box>
        {trend !== undefined && (
          <Box
            display="flex"
            alignItems="center"
            pt={2}
            mt={2}
            borderTop="1px solid rgba(255,255,255,0.2)"
          >
            {trend >= 0 ? (
              <TrendingUp sx={{ fontSize: 18, mr: 0.5 }} />
            ) : (
              <TrendingDown sx={{ fontSize: 18, mr: 0.5 }} />
            )}
            <Typography variant="body2" sx={{ fontWeight: 600 }}>
              {Math.abs(trend)}% vs last period
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  )
}

// Period Stats Card
interface PeriodCardProps {
  title: string
  icon: React.ReactNode
  stats: any
  color: string
  onExpand: () => void
}

const PeriodCard: React.FC<PeriodCardProps> = ({ title, icon, stats, color, onExpand }) => {
  return (
    <Paper
      onClick={onExpand}
      sx={{
        p: 3,
        borderRadius: 3,
        cursor: 'pointer',
        transition: 'all 0.3s ease',
        border: '1px solid',
        borderColor: 'divider',
        '&:hover': {
          transform: 'translateY(-4px)',
          boxShadow: '0 12px 24px rgba(0,0,0,0.1)',
          borderColor: color,
        },
      }}
    >
      <Box display="flex" alignItems="center" gap={2} mb={2}>
        <Avatar sx={{ bgcolor: `${color}20`, color: color, width: 48, height: 48 }}>
          {icon}
        </Avatar>
        <Box flex={1}>
          <Typography variant="h6" fontWeight={700} color={color}>
            {title}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            Click to view details
          </Typography>
        </Box>
      </Box>
      <Divider sx={{ my: 2 }} />
      <Grid container spacing={2}>
        <Grid item xs={6}>
          <Box>
            <Typography variant="body2" color="text.secondary" fontSize="0.75rem">
              Total Jobs
            </Typography>
            <Typography variant="h5" fontWeight={700}>
              {stats.jobs}
            </Typography>
          </Box>
        </Grid>
        <Grid item xs={6}>
          <Box>
            <Typography variant="body2" color="text.secondary" fontSize="0.75rem">
              Files Tested
            </Typography>
            <Typography variant="h5" fontWeight={700}>
              {stats.files}
            </Typography>
          </Box>
        </Grid>
        <Grid item xs={6}>
          <Box display="flex" alignItems="center" gap={1}>
            <CheckCircle sx={{ fontSize: 16, color: colors.success }} />
            <Typography variant="body2" color={colors.success} fontWeight={600}>
              {stats.success} Success
            </Typography>
          </Box>
        </Grid>
        <Grid item xs={6}>
          <Box display="flex" alignItems="center" gap={1}>
            <Error sx={{ fontSize: 16, color: colors.danger }} />
            <Typography variant="body2" color={colors.danger} fontWeight={600}>
              {stats.failed} Failed
            </Typography>
          </Box>
        </Grid>
      </Grid>
    </Paper>
  )
}

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<any>(null)
  const [filterType, setFilterType] = useState<string>('all')
  const [loading, setLoading] = useState(true)
  const [expandedPeriod, setExpandedPeriod] = useState<string | null>(null)
  const [searchTerm, setSearchTerm] = useState('')
  const [page, setPage] = useState(0)
  const [rowsPerPage] = useState(25)

  useEffect(() => {
    fetchStats()
  }, [])

  const fetchStats = async () => {
    setLoading(true)
    try {
      const data = await validationApi.getStatistics()
      setStats(data)
    } catch (err) {
      console.error('Error fetching statistics:', err)
    } finally {
      setLoading(false)
    }
  }

  // Filter statistics based on selected type
  const getFilteredStats = () => {
    if (!stats) {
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
        if (filterType === 'pdf') return job.type.includes('pdf')
        if (filterType === 'database') return job.type.includes('database')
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

    const allFilteredJobs = [
      ...filterByType(stats.daily?.details || []),
      ...filterByType(stats.weekly?.details || []),
      ...filterByType(stats.monthly?.details || []),
    ]

    const uniqueJobs = Array.from(
      new Map(allFilteredJobs.map((job) => [job.job_id, job])).values()
    )
    const totalMetrics = calculateMetrics(uniqueJobs)

    return {
      daily: calculateMetrics(filterByType(stats.daily?.details || [])),
      weekly: calculateMetrics(filterByType(stats.weekly?.details || [])),
      monthly: calculateMetrics(filterByType(stats.monthly?.details || [])),
      total: totalMetrics,
      by_type: stats.by_type || {},
    }
  }

  const filteredStats = getFilteredStats()

  // Get period details
  const getPeriodDetails = (period: string) => {
    const data = filteredStats[period as keyof typeof filteredStats]
    if (!data || typeof data !== 'object' || !('details' in data)) return []
    return (data as any).details || []
  }

  // Search and pagination
  const currentDetails = expandedPeriod ? getPeriodDetails(expandedPeriod) : []
  const filteredDetails = currentDetails.filter((job: any) =>
    Object.values(job).some((val) =>
      String(val).toLowerCase().includes(searchTerm.toLowerCase())
    )
  )
  const paginatedDetails = filteredDetails.slice(
    page * rowsPerPage,
    page * rowsPerPage + rowsPerPage
  )

  if (loading) {
    return (
      <Box
        display="flex"
        flexDirection="column"
        justifyContent="center"
        alignItems="center"
        minHeight="80vh"
      >
        <LinearProgress sx={{ width: '50%', mb: 2 }} />
        <Typography variant="body2" color="text.secondary">
          Loading validation statistics...
        </Typography>
      </Box>
    )
  }

  return (
    <Box
      sx={{
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)',
        pb: 6,
      }}
    >
      <Container maxWidth="xl">
        {/* Header */}
        <Box pt={4} pb={3}>
          <Box
            display="flex"
            justifyContent="space-between"
            alignItems="center"
            flexWrap="wrap"
            gap={2}
            mb={3}
          >
            <Box>
              <Typography
                variant="h3"
                sx={{
                  fontWeight: 700,
                  background: 'linear-gradient(135deg, #1e40af 0%, #7c3aed 100%)',
                  backgroundClip: 'text',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                  mb: 1,
                }}
              >
                Validation Dashboard
              </Typography>
              <Typography variant="body1" color="text.secondary" fontWeight={500}>
                Real-time monitoring and analytics for all validation operations
              </Typography>
            </Box>
            <Box display="flex" gap={2} alignItems="center">
              <FormControl size="small" sx={{ minWidth: 200 }}>
                <InputLabel>Filter by Type</InputLabel>
                <Select
                  value={filterType}
                  label="Filter by Type"
                  onChange={(e) => setFilterType(e.target.value)}
                  startAdornment={
                    <FilterList sx={{ ml: 1, mr: -0.5, fontSize: 20, color: 'action.active' }} />
                  }
                >
                  <MenuItem value="all">
                    <Box display="flex" alignItems="center" gap={1}>
                      <AllInclusive sx={{ fontSize: 20 }} />
                      <span>All Types</span>
                    </Box>
                  </MenuItem>
                  <MenuItem value="excel">
                    <Box display="flex" alignItems="center" gap={1}>
                      <TableChart sx={{ fontSize: 20, color: colors.success }} />
                      <span>Excel</span>
                    </Box>
                  </MenuItem>
                  <MenuItem value="csv">
                    <Box display="flex" alignItems="center" gap={1}>
                      <Dataset sx={{ fontSize: 20, color: colors.blue }} />
                      <span>CSV</span>
                    </Box>
                  </MenuItem>
                </Select>
              </FormControl>
              <Tooltip title="Refresh Data">
                <IconButton
                  onClick={fetchStats}
                  sx={{
                    bgcolor: 'primary.main',
                    color: 'white',
                    '&:hover': { bgcolor: 'primary.dark' },
                  }}
                >
                  <Refresh />
                </IconButton>
              </Tooltip>
            </Box>
          </Box>
        </Box>

        {/* Primary Statistics - Premium Cards */}
        <Grid container spacing={3} mb={4}>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              title="Total Validations"
              value={filteredStats.total.jobs}
              subtitle="All time jobs"
              icon={<BarChart sx={{ fontSize: 28 }} />}
              gradient={`${colors.blue}, ${colors.primary}`}
              trend={12}
              delay={0}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              title="Success Rate"
              value={
                filteredStats.total.jobs > 0
                  ? Math.round((filteredStats.total.success / filteredStats.total.jobs) * 100)
                  : 0
              }
              subtitle={`${filteredStats.total.success} successful`}
              icon={<CheckCircle sx={{ fontSize: 28 }} />}
              gradient={`${colors.success}, #15803d`}
              trend={8}
              delay={0.1}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              title="Files Tested"
              value={filteredStats.total.files}
              subtitle="Total files processed"
              icon={<Speed sx={{ fontSize: 28 }} />}
              gradient={`${colors.warning}, #ea580c`}
              trend={15}
              delay={0.2}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              title="Failed Jobs"
              value={filteredStats.total.failed}
              subtitle={`${
                filteredStats.total.jobs > 0
                  ? Math.round((filteredStats.total.failed / filteredStats.total.jobs) * 100)
                  : 0
              }% failure rate`}
              icon={<Error sx={{ fontSize: 28 }} />}
              gradient={`${colors.danger}, #b91c1c`}
              trend={-5}
              delay={0.3}
            />
          </Grid>
        </Grid>

        {/* Period Cards */}
        <Box mb={4}>
          <Typography
            variant="h5"
            fontWeight={700}
            mb={3}
            sx={{
              display: 'flex',
              alignItems: 'center',
              gap: 1,
            }}
          >
            <CalendarToday sx={{ fontSize: 24 }} />
            Time Period Statistics
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} md={4}>
              <PeriodCard
                title="Today"
                icon={<CalendarToday />}
                stats={filteredStats.daily}
                color={colors.success}
                onExpand={() =>
                  setExpandedPeriod(expandedPeriod === 'daily' ? null : 'daily')
                }
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <PeriodCard
                title="This Week"
                icon={<CalendarToday />}
                stats={filteredStats.weekly}
                color={colors.purple}
                onExpand={() =>
                  setExpandedPeriod(expandedPeriod === 'weekly' ? null : 'weekly')
                }
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <PeriodCard
                title="This Month"
                icon={<CalendarToday />}
                stats={filteredStats.monthly}
                color={colors.blue}
                onExpand={() =>
                  setExpandedPeriod(expandedPeriod === 'monthly' ? null : 'monthly')
                }
              />
            </Grid>
          </Grid>
        </Box>

        {/* Detailed Table - Only shown when period is expanded */}
        {expandedPeriod && currentDetails.length > 0 && (
          <Paper
            sx={{
              borderRadius: 3,
              overflow: 'hidden',
              boxShadow: '0 8px 24px rgba(0,0,0,0.08)',
            }}
          >
            <Box p={3} pb={2}>
              <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
                <Typography variant="h6" fontWeight={700}>
                  {expandedPeriod === 'daily'
                    ? "Today's Validations"
                    : expandedPeriod === 'weekly'
                      ? "This Week's Validations"
                      : "This Month's Validations"}
                </Typography>
                <TextField
                  size="small"
                  placeholder="Search..."
                  value={searchTerm}
                  onChange={(e) => {
                    setSearchTerm(e.target.value)
                    setPage(0)
                  }}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <Search />
                      </InputAdornment>
                    ),
                  }}
                  sx={{ width: 300 }}
                />
              </Box>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow sx={{ bgcolor: alpha(colors.primary, 0.08) }}>
                      <TableCell sx={{ fontWeight: 700 }}>Time</TableCell>
                      <TableCell sx={{ fontWeight: 700 }}>Source File</TableCell>
                      <TableCell sx={{ fontWeight: 700 }}>Target File</TableCell>
                      <TableCell sx={{ fontWeight: 700 }}>Type</TableCell>
                      <TableCell sx={{ fontWeight: 700 }}>Category</TableCell>
                      <TableCell sx={{ fontWeight: 700 }}>Developer</TableCell>
                      <TableCell sx={{ fontWeight: 700 }}>Status</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {paginatedDetails.map((job: any) => (
                      <TableRow
                        key={job.job_id}
                        hover
                        sx={{
                          '&:nth-of-type(even)': { bgcolor: 'rgba(0,0,0,0.02)' },
                          transition: 'all 0.2s ease',
                          '&:hover': {
                            bgcolor: alpha(colors.primary, 0.04),
                            transform: 'scale(1.01)',
                          },
                        }}
                      >
                        <TableCell sx={{ fontSize: '0.875rem' }}>{job.time}</TableCell>
                        <TableCell sx={{ fontSize: '0.875rem', fontWeight: 500 }}>
                          {job.source_file}
                        </TableCell>
                        <TableCell sx={{ fontSize: '0.875rem', fontWeight: 500 }}>
                          {job.target_file}
                        </TableCell>
                        <TableCell>
                          <Chip
                            label={job.type}
                            size="small"
                            sx={{
                              fontWeight: 600,
                              bgcolor: alpha(colors.blue, 0.1),
                              color: colors.blue,
                            }}
                          />
                        </TableCell>
                        <TableCell
                          sx={{
                            fontSize: '0.875rem',
                            fontStyle: job.metadata?.category ? 'normal' : 'italic',
                            color: job.metadata?.category ? 'text.primary' : 'text.disabled',
                          }}
                        >
                          {job.metadata?.category || '-'}
                        </TableCell>
                        <TableCell
                          sx={{
                            fontSize: '0.875rem',
                            fontStyle: job.metadata?.developer ? 'normal' : 'italic',
                            color: job.metadata?.developer ? 'text.primary' : 'text.disabled',
                          }}
                        >
                          {job.metadata?.developer || '-'}
                        </TableCell>
                        <TableCell>
                          <Chip
                            label={job.status}
                            size="small"
                            color={job.status === 'completed' ? 'success' : 'error'}
                            sx={{ fontWeight: 600 }}
                          />
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
              {filteredDetails.length > rowsPerPage && (
                <TablePagination
                  component="div"
                  count={filteredDetails.length}
                  page={page}
                  onPageChange={(_, newPage) => setPage(newPage)}
                  rowsPerPage={rowsPerPage}
                  rowsPerPageOptions={[25]}
                  sx={{ borderTop: '1px solid', borderColor: 'divider' }}
                />
              )}
            </Box>
          </Paper>
        )}
      </Container>
    </Box>
  )
}

export default Dashboard
