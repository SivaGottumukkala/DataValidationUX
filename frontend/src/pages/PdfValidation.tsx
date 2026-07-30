/**
 * PdfValidation - Page for PDF validation
 */

import React from 'react'
import { Container, Typography, Box, Paper, Chip } from '@mui/material'
import ConstructionIcon from '@mui/icons-material/Construction'

const PdfValidation: React.FC = () => {
  return (
    <Container maxWidth="md" sx={{ py: 3 }}>
      {/* Header */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="h5" gutterBottom sx={{ fontWeight: 600, mb: 1 }}>
          PDF Validation
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Compare PDF files with content extraction and analysis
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
          PDF validation feature is under development
        </Typography>
        <Chip label="Phase 7 - In Progress" color="primary" size="small" />
      </Paper>

      <Box sx={{ mt: 3, p: 2, bgcolor: 'background.paper', borderRadius: 2, border: '1px solid', borderColor: 'divider' }}>
        <Typography variant="subtitle2" sx={{ mb: 1, fontWeight: 600 }}>
          Planned Features:
        </Typography>
        <ul style={{ margin: 0, paddingLeft: 20 }}>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>PDF content extraction and comparison</Typography></li>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>Text-based and image-based validation</Typography></li>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>Table detection and comparison</Typography></li>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>Batch PDF processing</Typography></li>
          <li><Typography variant="body2" sx={{ fontSize: '0.85rem' }}>Visual difference highlighting</Typography></li>
        </ul>
      </Box>
    </Container>
  )
}

export default PdfValidation
