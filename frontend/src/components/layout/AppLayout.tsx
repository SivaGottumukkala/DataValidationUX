/**
 * AppLayout - Main layout with navigation
 */

import React from 'react'
import { Outlet, Link as RouterLink, useLocation } from 'react-router-dom'
import {
  AppBar,
  Box,
  Toolbar,
  Typography,
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  useTheme,
  useMediaQuery,
  IconButton,
  Avatar,
  Divider,
  Chip,
  Collapse,
} from '@mui/material'
import MenuIcon from '@mui/icons-material/Menu'
import DashboardIcon from '@mui/icons-material/Dashboard'
import DescriptionIcon from '@mui/icons-material/Description'
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf'
import FolderIcon from '@mui/icons-material/Folder'
import HistoryIcon from '@mui/icons-material/History'
import AssessmentIcon from '@mui/icons-material/Assessment'
import StorageIcon from '@mui/icons-material/Storage'
import ExpandLess from '@mui/icons-material/ExpandLess'
import ExpandMore from '@mui/icons-material/ExpandMore'
import InsertDriveFileIcon from '@mui/icons-material/InsertDriveFile'

const drawerWidth = 260

// Hierarchical menu structure
const menuGroups = [
  { type: 'link', text: 'Dashboard', icon: <DashboardIcon />, path: '/', color: '#2563eb' },
  // Hidden for now: Reports Metrics
  // { type: 'link', text: 'Reports Metrics', icon: <AssessmentIcon />, path: '/reports-metrics', color: '#8b5cf6' },
  // Hidden for demo: PDF, Database, Executive Dashboard
  // { type: 'link', text: 'Executive Dashboard', icon: <AssessmentIcon />, path: '/enhanced-dashboard', color: '#8b5cf6' },
  {
    type: 'group',
    text: 'Excel',
    icon: <DescriptionIcon />,
    color: '#10b981',
    items: [
      { text: 'Single', icon: <InsertDriveFileIcon />, path: '/excel-single', color: '#10b981' },
      { text: 'Batch', icon: <FolderIcon />, path: '/excel-batch', color: '#059669' },
    ],
  },
  {
    type: 'group',
    text: 'CSV',
    icon: <DescriptionIcon />,
    color: '#14b8a6',
    items: [
      { text: 'Single', icon: <InsertDriveFileIcon />, path: '/csv-single', color: '#14b8a6' },
      { text: 'Batch', icon: <FolderIcon />, path: '/csv-batch', color: '#0d9488' },
    ],
  },
  // Hidden for demo: PDF
  // {
  //   type: 'group',
  //   text: 'PDF',
  //   icon: <PictureAsPdfIcon />,
  //   color: '#f59e0b',
  //   items: [
  //     { text: 'Single', icon: <InsertDriveFileIcon />, path: '/pdf-single', color: '#f59e0b' },
  //   ],
  // },
  // Hidden for demo: Database
  // { type: 'link', text: 'Database', icon: <StorageIcon />, path: '/database-validation', color: '#8b5cf6' },
  { type: 'link', text: 'History', icon: <HistoryIcon />, path: '/history', color: '#64748b' },
]

const AppLayout: React.FC = () => {
  const theme = useTheme()
  const location = useLocation()
  const isMobile = useMediaQuery(theme.breakpoints.down('md'))
  const [mobileOpen, setMobileOpen] = React.useState(false)
  const [openGroups, setOpenGroups] = React.useState<Record<string, boolean>>({
    Excel: false,
    CSV: false,
    PDF: false,
    Text: false,
  })

  // Auto-expand group when navigating to a child page, or collapse all for standalone pages
  React.useEffect(() => {
    const currentPath = location.pathname
    // Find which group contains the current path
    const activeGroup = menuGroups.find((group) => {
      if (group.type === 'group') {
        return group.items?.some((item) => item.path === currentPath)
      }
      return false
    })

    setOpenGroups((prev) => {
      const allClosed = Object.keys(prev).reduce((acc, key) => {
        acc[key] = false
        return acc
      }, {} as Record<string, boolean>)

      // If active group found, expand it; otherwise keep all closed
      if (activeGroup) {
        return {
          ...allClosed,
          [activeGroup.text]: true,
        }
      }

      // For standalone pages (Dashboard, History, etc.), keep all groups closed
      return allClosed
    })
  }, [location.pathname])

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen)
  }

  const handleGroupToggle = (groupName: string) => {
    setOpenGroups((prev) => {
      const isCurrentlyOpen = prev[groupName]
      // Close all groups
      const allClosed = Object.keys(prev).reduce((acc, key) => {
        acc[key] = false
        return acc
      }, {} as Record<string, boolean>)
      // Toggle only the clicked group
      return {
        ...allClosed,
        [groupName]: !isCurrentlyOpen,
      }
    })
  }

  const drawer = (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column', bgcolor: '#f8fafc' }}>
      <Box sx={{ p: 3, display: 'flex', alignItems: 'center', gap: 2 }}>
        <Avatar sx={{ bgcolor: 'primary.main', width: 40, height: 40 }}>
          <AssessmentIcon />
        </Avatar>
        <Box>
          <Typography variant="h6" sx={{ fontWeight: 700, lineHeight: 1.2 }}>
            DataVal
          </Typography>
          <Typography variant="caption" color="text.secondary">
            Validation Suite
          </Typography>
        </Box>
      </Box>

      <Divider />

      <List sx={{ px: 2, py: 2, flexGrow: 1 }}>
        {menuGroups.map((group) => {
          if (group.type === 'link') {
            const isActive = location.pathname === group.path
            return (
              <ListItem key={group.text} disablePadding sx={{ mb: 0.5 }}>
                <ListItemButton
                  component={RouterLink}
                  to={group.path!}
                  sx={{
                    borderRadius: 2,
                    py: 1.5,
                    bgcolor: isActive ? 'primary.main' : 'transparent',
                    color: isActive ? 'white' : 'text.primary',
                    '&:hover': {
                      bgcolor: isActive ? 'primary.dark' : 'action.hover',
                    },
                    transition: 'all 0.2s',
                  }}
                >
                  <ListItemIcon sx={{
                    minWidth: 40,
                    color: isActive ? 'white' : group.color,
                  }}>
                    {group.icon}
                  </ListItemIcon>
                  <ListItemText
                    primary={group.text}
                    primaryTypographyProps={{
                      fontWeight: isActive ? 600 : 500,
                      fontSize: '0.95rem',
                    }}
                  />
                </ListItemButton>
              </ListItem>
            )
          } else {
            // Group with collapsible items
            const isOpen = openGroups[group.text]
            const hasActiveChild = group.items?.some((item) => location.pathname === item.path)

            return (
              <React.Fragment key={group.text}>
                <ListItem disablePadding sx={{ mb: 0.5 }}>
                  <ListItemButton
                    onClick={() => handleGroupToggle(group.text)}
                    sx={{
                      borderRadius: 2,
                      py: 1.5,
                      bgcolor: hasActiveChild ? 'action.selected' : 'transparent',
                      '&:hover': {
                        bgcolor: 'action.hover',
                      },
                      transition: 'all 0.2s',
                    }}
                  >
                    <ListItemIcon sx={{
                      minWidth: 40,
                      color: group.color,
                    }}>
                      {group.icon}
                    </ListItemIcon>
                    <ListItemText
                      primary={group.text}
                      primaryTypographyProps={{
                        fontWeight: hasActiveChild ? 600 : 500,
                        fontSize: '0.95rem',
                      }}
                    />
                    {isOpen ? <ExpandLess /> : <ExpandMore />}
                  </ListItemButton>
                </ListItem>
                <Collapse in={isOpen} timeout="auto" unmountOnExit>
                  <List component="div" disablePadding>
                    {group.items?.map((item) => {
                      const isActive = location.pathname === item.path
                      return (
                        <ListItem key={item.path} disablePadding sx={{ pl: 2, mb: 0.5 }}>
                          <ListItemButton
                            component={RouterLink}
                            to={item.path}
                            sx={{
                              borderRadius: 2,
                              py: 1.25,
                              bgcolor: isActive ? 'primary.main' : 'transparent',
                              color: isActive ? 'white' : 'text.primary',
                              '&:hover': {
                                bgcolor: isActive ? 'primary.dark' : 'action.hover',
                              },
                              transition: 'all 0.2s',
                            }}
                          >
                            <ListItemIcon sx={{
                              minWidth: 36,
                              color: isActive ? 'white' : item.color,
                            }}>
                              {item.icon}
                            </ListItemIcon>
                            <ListItemText
                              primary={item.text}
                              primaryTypographyProps={{
                                fontWeight: isActive ? 600 : 500,
                                fontSize: '0.9rem',
                              }}
                            />
                          </ListItemButton>
                        </ListItem>
                      )
                    })}
                  </List>
                </Collapse>
              </React.Fragment>
            )
          }
        })}
      </List>

      <Divider />

      {/* Phase indicator hidden */}
    </Box>
  )

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      <AppBar
        position="fixed"
        elevation={0}
        sx={{
          zIndex: (theme) => theme.zIndex.drawer + 1,
          bgcolor: 'white',
          color: 'text.primary',
          borderBottom: '1px solid',
          borderColor: 'divider',
        }}
      >
        <Toolbar>
          {isMobile && (
            <IconButton
              color="inherit"
              edge="start"
              onClick={handleDrawerToggle}
              sx={{ mr: 2 }}
            >
              <MenuIcon />
            </IconButton>
          )}
          <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1, fontWeight: 700 }}>
            BOBJ-PBI Reports Validation
          </Typography>
          <Chip label="v1.0.0" size="small" variant="outlined" />
        </Toolbar>
      </AppBar>

      {/* Drawer */}
      <Box
        component="nav"
        sx={{ width: { md: drawerWidth }, flexShrink: { md: 0 } }}
      >
        {isMobile ? (
          <Drawer
            variant="temporary"
            open={mobileOpen}
            onClose={handleDrawerToggle}
            ModalProps={{ keepMounted: true }}
            sx={{
              '& .MuiDrawer-paper': {
                boxSizing: 'border-box',
                width: drawerWidth,
                border: 'none',
              },
            }}
          >
            {drawer}
          </Drawer>
        ) : (
          <Drawer
            variant="permanent"
            sx={{
              '& .MuiDrawer-paper': {
                boxSizing: 'border-box',
                width: drawerWidth,
                border: 'none',
                borderRight: '1px solid',
                borderColor: 'divider',
              },
            }}
            open
          >
            {drawer}
          </Drawer>
        )}
      </Box>

      {/* Main Content */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          p: { xs: 2, sm: 3, md: 4 },
          width: { md: `calc(100% - ${drawerWidth}px)` },
          bgcolor: 'background.default',
          minHeight: '100vh',
        }}
      >
        <Toolbar />
        <Outlet />
      </Box>
    </Box>
  )
}

export default AppLayout
