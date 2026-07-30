/**
 * DatabaseValidation - Page for database validation
 */

import React from 'react'
import { Container, Typography, Box, Paper, Chip, Grid } from '@mui/material'
import ConstructionIcon from '@mui/icons-material/Construction'

const DatabaseValidation: React.FC = () => {
  return (
    <Container maxWidth="md" sx={{ py: 3 }}>
      {/* Header */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 1 }}>
          Database Validation
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Validate database tables and schemas across different systems
        </Typography>
      </Box>

      <Paper
        elevation={0}
        sx={{
          p: 4,
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 2,
          textAlign: 'center',
        }}
      >
        <ConstructionIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
        <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
          Coming Soon
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          Database validation feature is under development
        </Typography>
        <Chip label="Phase 3 - Planned" color="warning" size="small" />
      </Paper>

      <Box sx={{ mt: 3, p: 2, bgcolor: 'background.paper', borderRadius: 2, border: '1px solid', borderColor: 'divider' }}>
        <Typography variant="subtitle2" sx={{ mb: 2, fontWeight: 600 }}>
          Supported Databases:
        </Typography>
        <Grid container spacing={1}>
          {['Oracle', 'SQL Server', 'PostgreSQL', 'MySQL', 'DB2', 'Informix', 'SQLite'].map((db) => (
            <Grid item key={db}>
              <Chip label={db} size="small" variant="outlined" />
            </Grid>
          ))}
        </Grid>

        <Typography variant="subtitle2" sx={{ mt: 2, mb: 1, fontWeight: 600 }}>
          Planned Features:
        </Typography>
        <ul style={{ margin: 0, paddingLeft: 20 }}>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>Table-to-table data comparison</Typography></li>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>Schema validation (columns, types, constraints)</Typography></li>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>Cross-database validation</Typography></li>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>Query-based validation</Typography></li>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>Connection pooling and optimization</Typography></li>
        </ul>
      </Box>
    </Container>
  )
}

export default DatabaseValidation
