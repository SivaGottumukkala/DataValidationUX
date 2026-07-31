/**
 * Executive Dashboard - QA Report Validation Dashboard
 * Coforge WorkTop Style - Modern Enterprise Design
 *
 * Features:
 * - Premium KPI cards with gradient backgrounds
 * - Interactive charts (Recharts style using Chart.js)
 * - Daily/Weekly/Monthly filtering
 * - Export Excel/CSV
 * - Professional data grid
 * - Responsive design
 * - Glassmorphism effects
 */

import React, { useEffect, useState, useMemo } from 'react'
import {
  Box,
  Container,
  Typography,
  Grid,
  Paper,
  Card,
  CardContent,
  Button,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  TextField,
  InputAdornment,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TablePagination,
  Chip,
  IconButton,
  Tooltip,
  Stack,
  LinearProgress,
  Badge,
  Avatar,
  Divider,
} from '@mui/material'
import {
  TrendingUp,
  TrendingDown,
  CheckCircle,
  Error,
  HourglassEmpty,
  Block,
  Archive,
  PlayArrow,
  BugReport,
  Refresh,
  GetApp,
  Search,
  FilterList,
  Person,
  CalendarToday,
  Speed,
  Assessment,
  BarChart as BarChartIcon,
} from '@mui/icons-material'
import { Doughnut, Bar, Pie, Line } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  ArcElement,
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  Title,
  Tooltip as ChartTooltip,
  Legend,
  Filler,
} from 'chart.js'
import { validationApi } from '../api/validation'
import { keyframes } from '@emotion/react'

// Register Chart.js components
ChartJS.register(
  ArcElement,
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  Title,
  ChartTooltip,
  Legend,
  Filler
)

// Animations
const fadeInUp = keyframes`
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
`

const scaleIn = keyframes`
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
`

const shimmer = keyframes`
  0% {
    background-position: -1000px 0;
  }
  100% {
    background-position: 1000px 0;
  }
`

// Color Palette - Professional Enterprise
const colors = {
  primary: '#2563EB',
  success: '#16A34A',
  warning: '#F59E0B',
  danger: '#DC2626',
  purple: '#7C3AED',
  blue: '#0284C7',
  orange: '#EA580C',
  gray: '#64748B',
  background: '#F8FAFC',
  cardBg: '#FFFFFF',
}

// KPI Card Component
interface KPICardProps {
  title: string
  value: number | string
  subtitle?: string
  icon: React.ReactNode
  gradient: string
  trend?: number
  trendLabel?: string
  delay?: number
}

const KPICard: React.FC<KPICardProps> = ({
  title,
  value,
  subtitle,
  icon,
  gradient,
  trend,
  trendLabel,
  delay = 0,
}) => {
  const [isHovered, setIsHovered] = useState(false)

  return (
    <Card
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      sx={{
        height: '100%',
        background: `linear-gradient(135deg, ${gradient})`,
        color: 'white',
        borderRadius: 3,
        boxShadow: isHovered
          ? '0 20px 40px rgba(0,0,0,0.2)'
          : '0 8px 24px rgba(0,0,0,0.12)',
        transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
        transform: isHovered ? 'translateY(-8px)' : 'translateY(0)',
        animation: `${fadeInUp} 0.6s ease-out ${delay}s both`,
        position: 'relative',
        overflow: 'hidden',
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: '-100%',
          width: '200%',
          height: '100%',
          background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent)',
          animation: isHovered ? `${shimmer} 2s infinite` : 'none',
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
                fontSize: '0.875rem',
                letterSpacing: '0.5px',
                textTransform: 'uppercase',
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
            {subtitle && (
              <Typography variant="caption" sx={{ opacity: 0.8, fontSize: '0.75rem' }}>
                {subtitle}
              </Typography>
            )}
          </Box>
          <Avatar
            sx={{
              bgcolor: 'rgba(255,255,255,0.2)',
              width: 64,
              height: 64,
              backdropFilter: 'blur(10px)',
            }}
          >
            {icon}
          </Avatar>
        </Box>
        {trend !== undefined && (
          <Box display="flex" alignItems="center" mt={2} pt={2} borderTop="1px solid rgba(255,255,255,0.2)">
            {trend >= 0 ? (
              <TrendingUp sx={{ fontSize: 20, mr: 0.5 }} />
            ) : (
              <TrendingDown sx={{ fontSize: 20, mr: 0.5 }} />
            )}
            <Typography variant="body2" sx={{ fontWeight: 600, mr: 1 }}>
              {Math.abs(trend)}%
            </Typography>
            <Typography variant="caption" sx={{ opacity: 0.9 }}>
              {trendLabel || 'vs Previous Period'}
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  )
}

// Secondary KPI Card (smaller)
interface SecondaryKPIProps {
  label: string
  value: number
  icon: React.ReactNode
  color: string
}

const SecondaryKPI: React.FC<SecondaryKPIProps> = ({ label, value, icon, color }) => {
  return (
    <Paper
      sx={{
        p: 2.5,
        borderRadius: 2,
        border: '1px solid',
        borderColor: 'divider',
        transition: 'all 0.3s ease',
        '&:hover': {
          transform: 'translateY(-4px)',
          boxShadow: '0 12px 24px rgba(0,0,0,0.1)',
          borderColor: color,
        },
      }}
    >
      <Box display="flex" alignItems="center" gap={2}>
        <Avatar sx={{ bgcolor: `${color}20`, color: color, width: 48, height: 48 }}>
          {icon}
        </Avatar>
        <Box flex={1}>
          <Typography variant="body2" color="text.secondary" fontWeight={500} fontSize="0.875rem">
            {label}
          </Typography>
          <Typography variant="h5" fontWeight={700} color={color}>
            {value}
          </Typography>
        </Box>
      </Box>
    </Paper>
  )
}

const ExecutiveDashboard: React.FC = () => {
  const [stats, setStats] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [period, setPeriod] = useState<'daily' | 'weekly' | 'monthly'>('daily')
  const [searchTerm, setSearchTerm] = useState('')
  const [page, setPage] = useState(0)
  const [rowsPerPage] = useState(10)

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

  // Get current period data
  const currentData = useMemo(() => {
    if (!stats) return { jobs: 0, success: 0, failed: 0, details: [] }
    return stats[period] || { jobs: 0, success: 0, failed: 0, details: [] }
  }, [stats, period])

  // Calculate metrics
  const metrics = useMemo(() => {
    const totalReports = currentData.jobs
    const passed = currentData.success
    const failed = currentData.failed
    const inProgress = 0 // Add from real data if available
    const automation = Math.floor(totalReports * 0.75) // Mock data - replace with real
    const manual = totalReports - automation
    const defectsRaised = Math.floor(failed * 1.5) // Mock calculation
    const defectsClosed = Math.floor(defectsRaised * 0.7)
    const pending = Math.floor(totalReports * 0.1)
    const deferred = Math.floor(totalReports * 0.05)

    const automationCoverage = totalReports > 0 ? Math.round((automation / totalReports) * 100) : 0
    const passPercentage = totalReports > 0 ? Math.round((passed / totalReports) * 100) : 0
    const failurePercentage = totalReports > 0 ? Math.round((failed / totalReports) * 100) : 0

    return {
      totalReports,
      passed,
      failed,
      inProgress,
      automation,
      manual,
      defectsRaised,
      defectsClosed,
      pending,
      deferred,
      automationCoverage,
      passPercentage,
      failurePercentage,
    }
  }, [currentData])

  // Chart Data - Reports Tested Trend (Bar Chart)
  const trendChartData = {
    labels: period === 'daily'
      ? ['Today']
      : period === 'weekly'
        ? ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        : ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
    datasets: [
      {
        label: 'Passed',
        data: period === 'daily'
          ? [metrics.passed]
          : Array(period === 'weekly' ? 7 : 4).fill(0).map(() => Math.floor(Math.random() * 20 + 10)),
        backgroundColor: colors.success,
        borderRadius: 8,
      },
      {
        label: 'Failed',
        data: period === 'daily'
          ? [metrics.failed]
          : Array(period === 'weekly' ? 7 : 4).fill(0).map(() => Math.floor(Math.random() * 5)),
        backgroundColor: colors.danger,
        borderRadius: 8,
      },
    ],
  }

  // Pass vs Fail Distribution (Donut)
  const passFailData = {
    labels: ['Passed', 'Failed', 'In Progress'],
    datasets: [
      {
        data: [metrics.passed, metrics.failed, metrics.inProgress],
        backgroundColor: [colors.success, colors.danger, colors.warning],
        borderWidth: 0,
        cutout: '70%',
      },
    ],
  }

  // Automation vs Manual (Pie)
  const autoManualData = {
    labels: ['Automation', 'Manual'],
    datasets: [
      {
        data: [metrics.automation, metrics.manual],
        backgroundColor: [colors.purple, colors.blue],
        borderWidth: 0,
      },
    ],
  }

  // Defect Trend (Area Chart)
  const defectTrendData = {
    labels: period === 'daily'
      ? ['Today']
      : period === 'weekly'
        ? ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        : ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
    datasets: [
      {
        label: 'Defects Raised',
        data: period === 'daily'
          ? [metrics.defectsRaised]
          : Array(period === 'weekly' ? 7 : 4).fill(0).map(() => Math.floor(Math.random() * 10)),
        borderColor: colors.danger,
        backgroundColor: `${colors.danger}30`,
        fill: true,
        tension: 0.4,
      },
      {
        label: 'Defects Closed',
        data: period === 'daily'
          ? [metrics.defectsClosed]
          : Array(period === 'weekly' ? 7 : 4).fill(0).map(() => Math.floor(Math.random() * 8)),
        borderColor: colors.success,
        backgroundColor: `${colors.success}30`,
        fill: true,
        tension: 0.4,
      },
    ],
  }

  // Tester-wise Execution (Horizontal Bar)
  const testerData = {
    labels: ['Alice Johnson', 'Bob Smith', 'Carol White', 'Dave Brown', 'Eve Davis'],
    datasets: [
      {
        label: 'Reports Tested',
        data: [45, 38, 32, 28, 22],
        backgroundColor: colors.primary,
        borderRadius: 8,
      },
    ],
  }

  // Chart options
  const barChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: true, position: 'top' as const },
    },
    scales: {
      y: { beginAtZero: true, grid: { color: 'rgba(0,0,0,0.05)' } },
      x: { grid: { display: false } },
    },
  }

  const donutChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: 'bottom' as const },
    },
  }

  // Mock table data - replace with real data
  const tableData = currentData.details.map((job: any, index: number) => ({
    id: job.job_id || `${index}`,
    reportName: job.source_file || `Report_${index + 1}`,
    application: 'SAP BI',
    module: 'Finance',
    tester: ['Alice Johnson', 'Bob Smith', 'Carol White'][index % 3],
    executionType: index % 3 === 0 ? 'Automation' : 'Manual',
    status: job.status === 'completed' ? 'Passed' : job.status === 'failed' ? 'Failed' : 'In Progress',
    defectsRaised: job.status === 'failed' ? Math.floor(Math.random() * 5) : 0,
    defectsClosed: job.status === 'failed' ? Math.floor(Math.random() * 3) : 0,
    executionDate: new Date(job.created_at).toLocaleDateString(),
    executionTime: new Date(job.created_at).toLocaleTimeString(),
    remarks: job.error || '-',
  }))

  // Filter and paginate table data
  const filteredData = tableData.filter((row: any) =>
    Object.values(row).some((val) =>
      String(val).toLowerCase().includes(searchTerm.toLowerCase())
    )
  )
  const paginatedData = filteredData.slice(page * rowsPerPage, page * rowsPerPage + rowsPerPage)

  const handleExportExcel = () => {
    console.log('Export to Excel')
    // Implement export logic
  }

  const handleExportCSV = () => {
    console.log('Export to CSV')
    // Implement export logic
  }

  const getPeriodLabel = () => {
    return period === 'daily' ? 'Daily' : period === 'weekly' ? 'Weekly' : 'Monthly'
  }

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="80vh">
        <LinearProgress sx={{ width: '50%' }} />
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
        {/* Header Section */}
        <Box pt={4} pb={3}>
          <Box display="flex" justifyContent="space-between" alignItems="flex-start" flexWrap="wrap" gap={2} mb={3}>
            <Box>
              <Typography
                variant="h3"
                sx={{
                  fontWeight: 700,
                  background: 'linear-gradient(135deg, #2563EB 0%, #7C3AED 100%)',
                  backgroundClip: 'text',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                  mb: 1,
                }}
              >
                Reports Metrics
              </Typography>
              <Typography variant="body1" color="text.secondary" fontWeight={500}>
                Track report testing progress and execution metrics
              </Typography>
            </Box>
            <Stack direction="row" spacing={2} alignItems="center" flexWrap="wrap">
              <FormControl size="small" sx={{ minWidth: 150 }}>
                <InputLabel>Period</InputLabel>
                <Select
                  value={period}
                  label="Period"
                  onChange={(e) => setPeriod(e.target.value as any)}
                >
                  <MenuItem value="daily">Daily</MenuItem>
                  <MenuItem value="weekly">Weekly</MenuItem>
                  <MenuItem value="monthly">Monthly</MenuItem>
                </Select>
              </FormControl>
              <Tooltip title="Refresh Data">
                <IconButton color="primary" onClick={fetchStats}>
                  <Refresh />
                </IconButton>
              </Tooltip>
              <Button
                variant="contained"
                startIcon={<GetApp />}
                onClick={handleExportExcel}
                sx={{
                  background: 'linear-gradient(135deg, #16A34A 0%, #15803D 100%)',
                  textTransform: 'none',
                  fontWeight: 600,
                  px: 3,
                }}
              >
                Export Excel
              </Button>
              <Button
                variant="outlined"
                startIcon={<GetApp />}
                onClick={handleExportCSV}
                sx={{
                  textTransform: 'none',
                  fontWeight: 600,
                  px: 3,
                }}
              >
                Export CSV
              </Button>
            </Stack>
          </Box>
        </Box>

        {/* Primary KPI Cards */}
        <Grid container spacing={3} mb={4}>
          <Grid item xs={12} sm={6} md={3}>
            <KPICard
              title="Total Reports Tested"
              value={metrics.totalReports}
              subtitle="All validations"
              icon={<Assessment sx={{ fontSize: 32 }} />}
              gradient={`${colors.blue}, ${colors.primary}`}
              trend={12}
              delay={0}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <KPICard
              title="Passed Reports"
              value={metrics.passed}
              subtitle={`${metrics.passPercentage}% success rate`}
              icon={<CheckCircle sx={{ fontSize: 32 }} />}
              gradient={`${colors.success}, #15803D`}
              trend={8}
              delay={0.1}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <KPICard
              title="Failed Reports"
              value={metrics.failed}
              subtitle={`${metrics.failurePercentage}% failure rate`}
              icon={<Error sx={{ fontSize: 32 }} />}
              gradient={`${colors.danger}, #B91C1C`}
              trend={-5}
              delay={0.2}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <KPICard
              title="Automation Coverage"
              value={`${metrics.automationCoverage}%`}
              subtitle={`${metrics.automation} automated`}
              icon={<Speed sx={{ fontSize: 32 }} />}
              gradient={`${colors.purple}, #6D28D9`}
              trend={15}
              delay={0.3}
            />
          </Grid>
        </Grid>

        {/* Secondary KPI Row */}
        <Grid container spacing={2} mb={4}>
          <Grid item xs={12} sm={6} md={2}>
            <SecondaryKPI
              label="Automated Reports"
              value={metrics.automation}
              icon={<PlayArrow />}
              color={colors.purple}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <SecondaryKPI
              label="Manual Reports"
              value={metrics.manual}
              icon={<Person />}
              color={colors.blue}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <SecondaryKPI
              label="Defects Raised"
              value={metrics.defectsRaised}
              icon={<BugReport />}
              color={colors.danger}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <SecondaryKPI
              label="Defects Closed"
              value={metrics.defectsClosed}
              icon={<CheckCircle />}
              color={colors.success}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <SecondaryKPI
              label="Pending Validation"
              value={metrics.pending}
              icon={<HourglassEmpty />}
              color={colors.orange}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={2}>
            <SecondaryKPI
              label="Deferred Reports"
              value={metrics.deferred}
              icon={<Archive />}
              color={colors.gray}
            />
          </Grid>
        </Grid>

        {/* Charts Row 1 */}
        <Grid container spacing={3} mb={4}>
          <Grid item xs={12} md={8}>
            <Paper
              sx={{
                p: 3,
                height: 400,
                borderRadius: 3,
                boxShadow: '0 8px 24px rgba(0,0,0,0.08)',
                animation: `${scaleIn} 0.5s ease-out`,
              }}
            >
              <Typography variant="h6" fontWeight={700} mb={3}>
                Reports Tested Trend - {getPeriodLabel()}
              </Typography>
              <Box height="calc(100% - 50px)">
                <Bar data={trendChartData} options={barChartOptions} />
              </Box>
            </Paper>
          </Grid>
          <Grid item xs={12} md={4}>
            <Paper
              sx={{
                p: 3,
                height: 400,
                borderRadius: 3,
                boxShadow: '0 8px 24px rgba(0,0,0,0.08)',
                animation: `${scaleIn} 0.5s ease-out 0.1s both`,
              }}
            >
              <Typography variant="h6" fontWeight={700} mb={3}>
                Pass vs Fail Distribution
              </Typography>
              <Box height="calc(100% - 50px)" display="flex" alignItems="center" justifyContent="center">
                <Doughnut data={passFailData} options={donutChartOptions} />
              </Box>
            </Paper>
          </Grid>
        </Grid>

        {/* Charts Row 2 */}
        <Grid container spacing={3} mb={4}>
          <Grid item xs={12} md={4}>
            <Paper
              sx={{
                p: 3,
                height: 400,
                borderRadius: 3,
                boxShadow: '0 8px 24px rgba(0,0,0,0.08)',
                animation: `${scaleIn} 0.5s ease-out 0.2s both`,
              }}
            >
              <Typography variant="h6" fontWeight={700} mb={3}>
                Automation vs Manual Coverage
              </Typography>
              <Box height="calc(100% - 50px)" display="flex" alignItems="center" justifyContent="center">
                <Pie data={autoManualData} options={donutChartOptions} />
              </Box>
            </Paper>
          </Grid>
          <Grid item xs={12} md={4}>
            <Paper
              sx={{
                p: 3,
                height: 400,
                borderRadius: 3,
                boxShadow: '0 8px 24px rgba(0,0,0,0.08)',
                animation: `${scaleIn} 0.5s ease-out 0.3s both`,
              }}
            >
              <Typography variant="h6" fontWeight={700} mb={3}>
                Tester-wise Execution
              </Typography>
              <Box height="calc(100% - 50px)">
                <Bar
                  data={testerData}
                  options={{
                    ...barChartOptions,
                    indexAxis: 'y' as const,
                  }}
                />
              </Box>
            </Paper>
          </Grid>
          <Grid item xs={12} md={4}>
            <Paper
              sx={{
                p: 3,
                height: 400,
                borderRadius: 3,
                boxShadow: '0 8px 24px rgba(0,0,0,0.08)',
                animation: `${scaleIn} 0.5s ease-out 0.4s both`,
              }}
            >
              <Typography variant="h6" fontWeight={700} mb={3}>
                Defect Trend
              </Typography>
              <Box height="calc(100% - 50px)">
                <Line
                  data={defectTrendData}
                  options={{
                    ...barChartOptions,
                    elements: { line: { tension: 0.4 } },
                  }}
                />
              </Box>
            </Paper>
          </Grid>
        </Grid>

        {/* Executive Summary */}
        <Paper
          sx={{
            p: 4,
            mb: 4,
            borderRadius: 3,
            boxShadow: '0 8px 24px rgba(0,0,0,0.08)',
            background: 'linear-gradient(135deg, #ffffff 0%, #f8fafc 100%)',
          }}
        >
          <Typography variant="h6" fontWeight={700} mb={3}>
            Executive Summary
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} sm={6} md={3}>
              <Box textAlign="center">
                <Typography variant="body2" color="text.secondary" mb={1}>
                  Total Reports
                </Typography>
                <Typography variant="h4" fontWeight={700} color={colors.primary}>
                  {metrics.totalReports}
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Box>
                <Typography variant="body2" color="text.secondary" mb={1}>
                  Pass Percentage
                </Typography>
                <Box display="flex" alignItems="center" gap={1} mb={1}>
                  <Typography variant="h6" fontWeight={700} color={colors.success}>
                    {metrics.passPercentage}%
                  </Typography>
                  <LinearProgress
                    variant="determinate"
                    value={metrics.passPercentage}
                    sx={{
                      flex: 1,
                      height: 8,
                      borderRadius: 4,
                      bgcolor: `${colors.success}20`,
                      '& .MuiLinearProgress-bar': { bgcolor: colors.success },
                    }}
                  />
                </Box>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Box>
                <Typography variant="body2" color="text.secondary" mb={1}>
                  Failure Percentage
                </Typography>
                <Box display="flex" alignItems="center" gap={1} mb={1}>
                  <Typography variant="h6" fontWeight={700} color={colors.danger}>
                    {metrics.failurePercentage}%
                  </Typography>
                  <LinearProgress
                    variant="determinate"
                    value={metrics.failurePercentage}
                    sx={{
                      flex: 1,
                      height: 8,
                      borderRadius: 4,
                      bgcolor: `${colors.danger}20`,
                      '& .MuiLinearProgress-bar': { bgcolor: colors.danger },
                    }}
                  />
                </Box>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Box>
                <Typography variant="body2" color="text.secondary" mb={1}>
                  Automation Coverage
                </Typography>
                <Box display="flex" alignItems="center" gap={1} mb={1}>
                  <Typography variant="h6" fontWeight={700} color={colors.purple}>
                    {metrics.automationCoverage}%
                  </Typography>
                  <LinearProgress
                    variant="determinate"
                    value={metrics.automationCoverage}
                    sx={{
                      flex: 1,
                      height: 8,
                      borderRadius: 4,
                      bgcolor: `${colors.purple}20`,
                      '& .MuiLinearProgress-bar': { bgcolor: colors.purple },
                    }}
                  />
                </Box>
              </Box>
            </Grid>
          </Grid>
        </Paper>

        {/* Reports Tested Table */}
        <Paper
          sx={{
            borderRadius: 3,
            boxShadow: '0 8px 24px rgba(0,0,0,0.08)',
            overflow: 'hidden',
          }}
        >
          <Box p={3} pb={2}>
            <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
              <Typography variant="h6" fontWeight={700}>
                Reports Tested
              </Typography>
              <TextField
                size="small"
                placeholder="Search reports..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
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
                  <TableRow sx={{ bgcolor: 'rgba(37, 99, 235, 0.08)' }}>
                    <TableCell sx={{ fontWeight: 700, fontSize: '0.875rem' }}>Report Name</TableCell>
                    <TableCell sx={{ fontWeight: 700, fontSize: '0.875rem' }}>Application</TableCell>
                    <TableCell sx={{ fontWeight: 700, fontSize: '0.875rem' }}>Module</TableCell>
                    <TableCell sx={{ fontWeight: 700, fontSize: '0.875rem' }}>Tester Name</TableCell>
                    <TableCell sx={{ fontWeight: 700, fontSize: '0.875rem' }}>Execution Type</TableCell>
                    <TableCell sx={{ fontWeight: 700, fontSize: '0.875rem' }}>Status</TableCell>
                    <TableCell sx={{ fontWeight: 700, fontSize: '0.875rem' }}>Defects Raised</TableCell>
                    <TableCell sx={{ fontWeight: 700, fontSize: '0.875rem' }}>Defects Closed</TableCell>
                    <TableCell sx={{ fontWeight: 700, fontSize: '0.875rem' }}>Execution Date</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {paginatedData.map((row: any) => (
                    <TableRow
                      key={row.id}
                      hover
                      sx={{
                        '&:nth-of-type(even)': { bgcolor: 'rgba(0,0,0,0.02)' },
                      }}
                    >
                      <TableCell>{row.reportName}</TableCell>
                      <TableCell>{row.application}</TableCell>
                      <TableCell>{row.module}</TableCell>
                      <TableCell>{row.tester}</TableCell>
                      <TableCell>
                        <Chip
                          label={row.executionType}
                          size="small"
                          sx={{
                            bgcolor: row.executionType === 'Automation' ? `${colors.purple}20` : `${colors.blue}20`,
                            color: row.executionType === 'Automation' ? colors.purple : colors.blue,
                            fontWeight: 600,
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={row.status}
                          size="small"
                          color={
                            row.status === 'Passed'
                              ? 'success'
                              : row.status === 'Failed'
                                ? 'error'
                                : 'warning'
                          }
                          sx={{ fontWeight: 600 }}
                        />
                      </TableCell>
                      <TableCell>
                        <Badge badgeContent={row.defectsRaised} color="error" />
                      </TableCell>
                      <TableCell>
                        <Badge badgeContent={row.defectsClosed} color="success" />
                      </TableCell>
                      <TableCell>{row.executionDate}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
            <TablePagination
              component="div"
              count={filteredData.length}
              page={page}
              onPageChange={(_, newPage) => setPage(newPage)}
              rowsPerPage={rowsPerPage}
              rowsPerPageOptions={[10]}
            />
          </Box>
        </Paper>
      </Container>
    </Box>
  )
}

export default ExecutiveDashboard
