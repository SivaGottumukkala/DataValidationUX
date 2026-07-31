/**
 * Enhanced Dashboard - Microsoft Fabric / Datadog Style
 * Features:
 * - Animated KPI cards
 * - Gradient backgrounds
 * - Interactive charts
 * - Validation health score
 * - Data quality score
 * - Dark/light mode
 * - Glassmorphism effects
 * - Executive-level layout
 */

import React, { useEffect, useState } from 'react'
import {
  Container,
  Box,
  Grid,
  Typography,
  Paper,
  Switch,
  FormControlLabel,
  useTheme,
  alpha,
  IconButton,
  Tooltip,
  Card,
  CardContent,
  LinearProgress,
  Chip,
  Avatar,
  Stack,
} from '@mui/material'
import {
  TrendingUp,
  TrendingDown,
  CheckCircle,
  Error,
  Speed,
  Assessment,
  LinkOutlined,
  Brightness4,
  Brightness7,
  Refresh,
  Download,
} from '@mui/icons-material'
import { Line, Doughnut, Bar } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  BarElement,
  Title,
  Tooltip as ChartTooltip,
  Legend,
  Filler,
} from 'chart.js'
import { validationApi } from '../api/validation'
import { keyframes } from '@emotion/react'

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  BarElement,
  Title,
  ChartTooltip,
  Legend,
  Filler
)

// Animations
const fadeIn = keyframes`
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
`

const pulse = keyframes`
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
`

const shimmer = keyframes`
  0% { background-position: -1000px 0; }
  100% { background-position: 1000px 0; }
`

interface KPICardProps {
  title: string
  value: string | number
  subtitle?: string
  trend?: number
  icon: React.ReactNode
  gradient: string
  delay?: number
  darkMode: boolean
}

const KPICard: React.FC<KPICardProps> = ({
  title,
  value,
  subtitle,
  trend,
  icon,
  gradient,
  delay = 0,
  darkMode,
}) => {
  const [isHovered, setIsHovered] = useState(false)

  return (
    <Card
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      sx={{
        height: '100%',
        background: darkMode
          ? `linear-gradient(135deg, ${gradient})`
          : `linear-gradient(135deg, ${gradient})`,
        backdropFilter: 'blur(10px)',
        border: darkMode ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(0,0,0,0.05)',
        borderRadius: 3,
        transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
        transform: isHovered ? 'translateY(-8px) scale(1.02)' : 'translateY(0) scale(1)',
        boxShadow: isHovered
          ? '0 20px 40px rgba(0,0,0,0.3)'
          : '0 4px 12px rgba(0,0,0,0.1)',
        animation: `${fadeIn} 0.6s ease-out ${delay}s both`,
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
      <CardContent sx={{ position: 'relative', zIndex: 1 }}>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start">
          <Box flex={1}>
            <Typography
              variant="body2"
              sx={{
                color: darkMode ? 'rgba(255,255,255,0.7)' : 'rgba(0,0,0,0.6)',
                fontWeight: 500,
                mb: 1,
                letterSpacing: '0.5px',
              }}
            >
              {title}
            </Typography>
            <Typography
              variant="h3"
              sx={{
                color: darkMode ? '#fff' : '#000',
                fontWeight: 700,
                mb: 0.5,
                animation: isHovered ? `${pulse} 1s ease-in-out` : 'none',
              }}
            >
              {value}
            </Typography>
            {subtitle && (
              <Typography
                variant="caption"
                sx={{ color: darkMode ? 'rgba(255,255,255,0.6)' : 'rgba(0,0,0,0.5)' }}
              >
                {subtitle}
              </Typography>
            )}
          </Box>
          <Avatar
            sx={{
              bgcolor: darkMode ? 'rgba(255,255,255,0.2)' : 'rgba(0,0,0,0.1)',
              width: 56,
              height: 56,
            }}
          >
            {icon}
          </Avatar>
        </Box>
        {trend !== undefined && (
          <Box display="flex" alignItems="center" mt={2}>
            {trend >= 0 ? (
              <TrendingUp sx={{ fontSize: 20, color: '#4caf50', mr: 0.5 }} />
            ) : (
              <TrendingDown sx={{ fontSize: 20, color: '#f44336', mr: 0.5 }} />
            )}
            <Typography
              variant="body2"
              sx={{
                color: trend >= 0 ? '#4caf50' : '#f44336',
                fontWeight: 600,
              }}
            >
              {Math.abs(trend)}% vs last period
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  )
}

interface HealthScoreProps {
  score: number
  label: string
  darkMode: boolean
}

const HealthScore: React.FC<HealthScoreProps> = ({ score, label, darkMode }) => {
  const getColor = (score: number) => {
    if (score >= 90) return '#4caf50'
    if (score >= 70) return '#ff9800'
    return '#f44336'
  }

  return (
    <Box textAlign="center">
      <Box
        sx={{
          position: 'relative',
          display: 'inline-flex',
          mb: 2,
        }}
      >
        <Box
          sx={{
            width: 160,
            height: 160,
            borderRadius: '50%',
            background: `conic-gradient(${getColor(score)} ${score * 3.6}deg, ${
              darkMode ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)'
            } 0deg)`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            position: 'relative',
            '&::before': {
              content: '""',
              position: 'absolute',
              width: '130px',
              height: '130px',
              borderRadius: '50%',
              background: darkMode ? '#1a1a1a' : '#fff',
            },
          }}
        >
          <Typography
            variant="h2"
            sx={{
              position: 'relative',
              fontWeight: 700,
              color: getColor(score),
            }}
          >
            {score}
          </Typography>
        </Box>
      </Box>
      <Typography variant="h6" sx={{ fontWeight: 600, mb: 0.5 }}>
        {label}
      </Typography>
      <Chip
        label={score >= 90 ? 'Excellent' : score >= 70 ? 'Good' : 'Needs Attention'}
        color={score >= 90 ? 'success' : score >= 70 ? 'warning' : 'error'}
        size="small"
      />
    </Box>
  )
}

interface ConnectionStatusProps {
  name: string
  status: 'online' | 'offline' | 'warning'
  lastSync?: string
  darkMode: boolean
}

const ConnectionStatus: React.FC<ConnectionStatusProps> = ({
  name,
  status,
  lastSync,
  darkMode,
}) => {
  const getStatusColor = () => {
    if (status === 'online') return '#4caf50'
    if (status === 'warning') return '#ff9800'
    return '#f44336'
  }

  return (
    <Paper
      sx={{
        p: 2,
        background: darkMode ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.02)',
        backdropFilter: 'blur(10px)',
        border: darkMode ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(0,0,0,0.05)',
        borderRadius: 2,
        transition: 'all 0.3s ease',
        '&:hover': {
          transform: 'translateY(-4px)',
          boxShadow: '0 8px 24px rgba(0,0,0,0.15)',
        },
      }}
    >
      <Box display="flex" alignItems="center" justifyContent="space-between">
        <Box display="flex" alignItems="center" gap={2}>
          <Box
            sx={{
              width: 12,
              height: 12,
              borderRadius: '50%',
              bgcolor: getStatusColor(),
              boxShadow: `0 0 8px ${getStatusColor()}`,
              animation: status === 'online' ? `${pulse} 2s infinite` : 'none',
            }}
          />
          <Box>
            <Typography variant="body1" fontWeight={600}>
              {name}
            </Typography>
            {lastSync && (
              <Typography variant="caption" color="text.secondary">
                Last sync: {lastSync}
              </Typography>
            )}
          </Box>
        </Box>
        <Chip
          label={status}
          size="small"
          sx={{
            bgcolor: getStatusColor(),
            color: '#fff',
            fontWeight: 600,
            textTransform: 'uppercase',
            fontSize: '0.7rem',
          }}
        />
      </Box>
    </Paper>
  )
}

const EnhancedDashboard: React.FC = () => {
  const theme = useTheme()
  const [darkMode, setDarkMode] = useState(false)
  const [stats, setStats] = useState<any>(null)
  const [loading, setLoading] = useState(true)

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

  // Calculate metrics
  const totalValidations = stats?.total?.jobs || 0
  const successRate = totalValidations
    ? Math.round(((stats?.total?.success || 0) / totalValidations) * 100)
    : 0
  const failureRate = totalValidations
    ? Math.round(((stats?.total?.failed || 0) / totalValidations) * 100)
    : 0

  // Health Score calculation (weighted)
  const healthScore = Math.round(
    successRate * 0.6 + // Success rate weight: 60%
    (stats?.daily?.jobs ? Math.min(100, (stats.daily.jobs / 10) * 100 * 0.2) : 0) + // Activity weight: 20%
    (stats?.by_type ? (Object.keys(stats.by_type).length / 5) * 100 * 0.2 : 0) // Diversity weight: 20%
  )

  // Data Quality Score (based on match percentages)
  const dataQualityScore = stats?.daily?.details
    ? Math.round(
        stats.daily.details.reduce((sum: number, job: any) => {
          return sum + (job.metadata?.match_percentage || 0)
        }, 0) / (stats.daily.details.length || 1)
      )
    : 0

  // Chart data
  const validationTrendData = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [
      {
        label: 'Success',
        data: [65, 75, 70, 80, 85, 78, 90],
        borderColor: '#4caf50',
        backgroundColor: 'rgba(76, 175, 80, 0.1)',
        fill: true,
        tension: 0.4,
      },
      {
        label: 'Failed',
        data: [10, 8, 12, 5, 3, 7, 4],
        borderColor: '#f44336',
        backgroundColor: 'rgba(244, 67, 54, 0.1)',
        fill: true,
        tension: 0.4,
      },
    ],
  }

  const validationTypeData = {
    labels: ['Excel', 'CSV', 'PDF', 'Database'],
    datasets: [
      {
        data: [
          stats?.by_type?.['excel-single'] || 0 + stats?.by_type?.['excel-batch'] || 0,
          stats?.by_type?.['csv-single'] || 0 + stats?.by_type?.['csv-batch'] || 0,
          stats?.by_type?.['pdf-single'] || 0,
          stats?.by_type?.['database'] || 0,
        ],
        backgroundColor: ['#1976d2', '#4caf50', '#f44336', '#ff9800'],
        borderWidth: 0,
      },
    ],
  }

  const performanceData = {
    labels: ['< 10s', '10-30s', '30-60s', '> 60s'],
    datasets: [
      {
        label: 'Validations',
        data: [45, 35, 15, 5],
        backgroundColor: [
          'rgba(76, 175, 80, 0.8)',
          'rgba(33, 150, 243, 0.8)',
          'rgba(255, 152, 0, 0.8)',
          'rgba(244, 67, 54, 0.8)',
        ],
        borderRadius: 8,
      },
    ],
  }

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: true,
        labels: {
          color: darkMode ? '#fff' : '#000',
          font: { size: 12 },
        },
      },
    },
    scales: {
      x: {
        ticks: { color: darkMode ? '#fff' : '#000' },
        grid: { color: darkMode ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)' },
      },
      y: {
        ticks: { color: darkMode ? '#fff' : '#000' },
        grid: { color: darkMode ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)' },
      },
    },
  }

  return (
    <Box
      sx={{
        minHeight: '100vh',
        background: darkMode
          ? 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 50%, #0f0f0f 100%)'
          : 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
        py: 4,
        transition: 'all 0.5s ease',
      }}
    >
      <Container maxWidth="xl">
        {/* Header */}
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={4}>
          <Box>
            <Typography
              variant="h3"
              sx={{
                fontWeight: 700,
                background: darkMode
                  ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
                  : 'linear-gradient(135deg, #1976d2 0%, #42a5f5 100%)',
                backgroundClip: 'text',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
                mb: 1,
              }}
            >
              Data Validation Command Center
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Real-time insights and performance metrics
            </Typography>
          </Box>
          <Stack direction="row" spacing={2}>
            <Tooltip title="Refresh">
              <IconButton onClick={fetchStats} sx={{ color: darkMode ? '#fff' : '#000' }}>
                <Refresh />
              </IconButton>
            </Tooltip>
            <Tooltip title="Download Report">
              <IconButton sx={{ color: darkMode ? '#fff' : '#000' }}>
                <Download />
              </IconButton>
            </Tooltip>
            <FormControlLabel
              control={
                <Switch
                  checked={darkMode}
                  onChange={(e) => setDarkMode(e.target.checked)}
                  icon={<Brightness7 />}
                  checkedIcon={<Brightness4 />}
                />
              }
              label=""
            />
          </Stack>
        </Box>

        {/* KPI Cards */}
        <Grid container spacing={3} mb={4}>
          <Grid item xs={12} sm={6} md={3}>
            <KPICard
              title="Total Validations"
              value={totalValidations}
              subtitle="All time"
              trend={12}
              icon={<Assessment sx={{ fontSize: 28, color: '#fff' }} />}
              gradient="rgba(25, 118, 210, 0.9), rgba(33, 150, 243, 0.9)"
              delay={0}
              darkMode={darkMode}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <KPICard
              title="Success Rate"
              value={`${successRate}%`}
              subtitle={`${stats?.total?.success || 0} successful`}
              trend={5}
              icon={<CheckCircle sx={{ fontSize: 28, color: '#fff' }} />}
              gradient="rgba(76, 175, 80, 0.9), rgba(129, 199, 132, 0.9)"
              delay={0.1}
              darkMode={darkMode}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <KPICard
              title="Today's Jobs"
              value={stats?.daily?.jobs || 0}
              subtitle={`${stats?.daily?.success || 0} completed`}
              trend={8}
              icon={<TrendingUp sx={{ fontSize: 28, color: '#fff' }} />}
              gradient="rgba(255, 152, 0, 0.9), rgba(251, 192, 45, 0.9)"
              delay={0.2}
              darkMode={darkMode}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <KPICard
              title="Failure Rate"
              value={`${failureRate}%`}
              subtitle={`${stats?.total?.failed || 0} failed`}
              trend={-3}
              icon={<Error sx={{ fontSize: 28, color: '#fff' }} />}
              gradient="rgba(244, 67, 54, 0.9), rgba(239, 83, 80, 0.9)"
              delay={0.3}
              darkMode={darkMode}
            />
          </Grid>
        </Grid>

        {/* Health Scores & Connection Status */}
        <Grid container spacing={3} mb={4}>
          <Grid item xs={12} md={4}>
            <Paper
              sx={{
                p: 4,
                height: '100%',
                background: darkMode ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.9)',
                backdropFilter: 'blur(10px)',
                border: darkMode ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(0,0,0,0.05)',
                borderRadius: 3,
                animation: `${fadeIn} 0.6s ease-out 0.4s both`,
              }}
            >
              <HealthScore score={healthScore} label="System Health" darkMode={darkMode} />
            </Paper>
          </Grid>
          <Grid item xs={12} md={4}>
            <Paper
              sx={{
                p: 4,
                height: '100%',
                background: darkMode ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.9)',
                backdropFilter: 'blur(10px)',
                border: darkMode ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(0,0,0,0.05)',
                borderRadius: 3,
                animation: `${fadeIn} 0.6s ease-out 0.5s both`,
              }}
            >
              <HealthScore score={dataQualityScore} label="Data Quality" darkMode={darkMode} />
            </Paper>
          </Grid>
          <Grid item xs={12} md={4}>
            <Paper
              sx={{
                p: 3,
                height: '100%',
                background: darkMode ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.9)',
                backdropFilter: 'blur(10px)',
                border: darkMode ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(0,0,0,0.05)',
                borderRadius: 3,
                animation: `${fadeIn} 0.6s ease-out 0.6s both`,
              }}
            >
              <Typography variant="h6" fontWeight={600} mb={3}>
                <LinkOutlined sx={{ mr: 1, verticalAlign: 'middle' }} />
                Connection Status
              </Typography>
              <Stack spacing={2}>
                <ConnectionStatus
                  name="Source System"
                  status="online"
                  lastSync="2 mins ago"
                  darkMode={darkMode}
                />
                <ConnectionStatus
                  name="Target System"
                  status="online"
                  lastSync="5 mins ago"
                  darkMode={darkMode}
                />
                <ConnectionStatus
                  name="Backup Storage"
                  status="warning"
                  lastSync="1 hour ago"
                  darkMode={darkMode}
                />
              </Stack>
            </Paper>
          </Grid>
        </Grid>

        {/* Charts */}
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            <Paper
              sx={{
                p: 3,
                height: 400,
                background: darkMode ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.9)',
                backdropFilter: 'blur(10px)',
                border: darkMode ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(0,0,0,0.05)',
                borderRadius: 3,
                animation: `${fadeIn} 0.6s ease-out 0.7s both`,
              }}
            >
              <Typography variant="h6" fontWeight={600} mb={3}>
                Validation Trends (Last 7 Days)
              </Typography>
              <Box height="calc(100% - 50px)">
                <Line data={validationTrendData} options={chartOptions} />
              </Box>
            </Paper>
          </Grid>
          <Grid item xs={12} md={4}>
            <Paper
              sx={{
                p: 3,
                height: 400,
                background: darkMode ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.9)',
                backdropFilter: 'blur(10px)',
                border: darkMode ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(0,0,0,0.05)',
                borderRadius: 3,
                animation: `${fadeIn} 0.6s ease-out 0.8s both`,
              }}
            >
              <Typography variant="h6" fontWeight={600} mb={3}>
                Validation Types
              </Typography>
              <Box height="calc(100% - 50px)">
                <Doughnut
                  data={validationTypeData}
                  options={{
                    ...chartOptions,
                    scales: undefined,
                  }}
                />
              </Box>
            </Paper>
          </Grid>
          <Grid item xs={12}>
            <Paper
              sx={{
                p: 3,
                height: 350,
                background: darkMode ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.9)',
                backdropFilter: 'blur(10px)',
                border: darkMode ? '1px solid rgba(255,255,255,0.1)' : '1px solid rgba(0,0,0,0.05)',
                borderRadius: 3,
                animation: `${fadeIn} 0.6s ease-out 0.9s both`,
              }}
            >
              <Typography variant="h6" fontWeight={600} mb={3}>
                Performance Distribution
              </Typography>
              <Box height="calc(100% - 50px)">
                <Bar data={performanceData} options={chartOptions} />
              </Box>
            </Paper>
          </Grid>
        </Grid>
      </Container>
    </Box>
  )
}

export default EnhancedDashboard
