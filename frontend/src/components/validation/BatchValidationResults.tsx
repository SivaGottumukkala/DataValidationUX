/**
 * BatchValidationResults - Nested accordion display for batch validation
 */

import React, { useState } from 'react'
import {
  Box,
  Typography,
  Grid,
  Paper,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  Alert,
  IconButton,
  Tooltip,
} from '@mui/material'
import ExpandMoreIcon from '@mui/icons-material/ExpandMore'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import ErrorIcon from '@mui/icons-material/Error'
import InfoIcon from '@mui/icons-material/Info'
import DownloadIcon from '@mui/icons-material/Download'
import { JobResultResponse } from '../../types/api'

interface BatchValidationResultsProps {
  result: JobResultResponse
  jobId: string
  onDownloadReport: (reportName: string) => void
}

const BatchValidationResults: React.FC<BatchValidationResultsProps> = ({ result, jobId, onDownloadReport }) => {
  const [expandedReport, setExpandedReport] = useState<string | null>(null)
  const [expandedSheet, setExpandedSheet] = useState<string | null>(null)

  if (!result.sheet_results || result.sheet_results.length === 0) {
    return <Alert severity="info">No validation results available</Alert>
  }

  // Group sheets by report/pair name
  const reportGroups = result.sheet_results.reduce((acc: any, sheet: any) => {
    const pairName = sheet.pair_name || 'Unknown Report'
    if (!acc[pairName]) {
      acc[pairName] = []
    }
    acc[pairName].push(sheet)
    return acc
  }, {})

  return (
    <Box>
      <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600, mb: 2, fontSize: '0.95rem' }}>
        Validation Reports ({Object.keys(reportGroups).length} pairs)
      </Typography>

      {Object.entries(reportGroups).map(([reportName, sheets]: [string, any]) => {
        // Calculate report-level metrics
        const reportTotalRows = sheets.reduce((sum: number, s: any) => sum + s.source_rows, 0)
        const reportIdentical = sheets.reduce((sum: number, s: any) => sum + s.identical_rows, 0)
        const reportDifferent = sheets.reduce((sum: number, s: any) => sum + s.different_rows, 0)
        const reportMatchPct = reportTotalRows > 0 ? (reportIdentical / reportTotalRows * 100) : 0

        return (
          <Accordion
            key={reportName}
            expanded={expandedReport === reportName}
            onChange={() => setExpandedReport(expandedReport === reportName ? null : reportName)}
            elevation={0}
            sx={{
              border: '1px solid',
              borderColor: 'divider',
              borderRadius: '8px !important',
              mb: 1.5,
              '&:before': { display: 'none' },
              overflow: 'hidden',
            }}
          >
            {/* Report Summary Header */}
            <AccordionSummary
              expandIcon={<ExpandMoreIcon />}
              sx={{
                bgcolor: reportMatchPct >= 95 ? '#f0fdf4' : reportMatchPct >= 80 ? '#fef3c7' : '#fee2e2',
                '&:hover': { bgcolor: reportMatchPct >= 95 ? '#dcfce7' : reportMatchPct >= 80 ? '#fde68a' : '#fecaca' },
                minHeight: 64,
                '& .MuiAccordionSummary-content': { my: 1 },
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', width: '100%', gap: 2, pr: 1 }}>
                <Box sx={{ flexGrow: 1 }}>
                  <Typography variant="body1" sx={{ fontWeight: 600, fontSize: '0.9rem', mb: 0.5 }}>
                    📄 {reportName}
                  </Typography>
                  <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.75rem' }}>
                    {sheets.length} sheet(s) • {reportTotalRows} rows • {reportIdentical} identical • {reportDifferent} different
                  </Typography>
                </Box>
                <Chip
                  label={`${reportMatchPct.toFixed(1)}%`}
                  size="small"
                  color={reportMatchPct >= 95 ? 'success' : reportMatchPct >= 80 ? 'warning' : 'error'}
                  sx={{ fontWeight: 600, fontSize: '0.75rem' }}
                />
                <Tooltip title="Download Report">
                  <IconButton
                    size="small"
                    onClick={(e) => {
                      e.stopPropagation()
                      onDownloadReport(reportName)
                    }}
                    sx={{ ml: 1 }}
                  >
                    <DownloadIcon sx={{ fontSize: 18 }} />
                  </IconButton>
                </Tooltip>
              </Box>
            </AccordionSummary>

            {/* Report Details - Nested Sheets */}
            <AccordionDetails sx={{ p: 0 }}>
              {sheets.map((sheet: any, sheetIdx: number) => {
                const sheetKey = `${reportName}_${sheetIdx}`
                return (
                  <Accordion
                    key={sheetKey}
                    expanded={expandedSheet === sheetKey}
                    onChange={() => setExpandedSheet(expandedSheet === sheetKey ? null : sheetKey)}
                    elevation={0}
                    disableGutters
                    sx={{
                      '&:before': { display: 'none' },
                      bgcolor: 'background.paper',
                    }}
                  >
                    {/* Sheet Summary */}
                    <AccordionSummary
                      expandIcon={<ExpandMoreIcon sx={{ fontSize: 18 }} />}
                      sx={{
                        bgcolor: 'background.default',
                        borderTop: '1px solid',
                        borderColor: 'divider',
                        minHeight: 48,
                        '&:hover': { bgcolor: 'action.hover' },
                        '& .MuiAccordionSummary-content': { my: 0.5 },
                      }}
                    >
                      <Box sx={{ display: 'flex', alignItems: 'center', width: '100%', gap: 2, pr: 2 }}>
                        <Typography variant="body2" sx={{ fontWeight: 500, fontSize: '0.85rem', flexGrow: 1 }}>
                          {sheet.name}
                        </Typography>
                        <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
                          <Typography variant="caption" sx={{ fontSize: '0.75rem', color: 'text.secondary' }}>
                            {sheet.source_rows} rows
                          </Typography>
                          <Chip
                            icon={sheet.different_rows === 0 ? <CheckCircleIcon sx={{ fontSize: 12 }} /> : <ErrorIcon sx={{ fontSize: 12 }} />}
                            label={`${sheet.match_percentage.toFixed(1)}%`}
                            size="small"
                            color={sheet.match_percentage >= 95 ? 'success' : sheet.match_percentage >= 80 ? 'warning' : 'error'}
                            variant="outlined"
                            sx={{ height: 22, fontSize: '0.7rem' }}
                          />
                        </Box>
                      </Box>
                    </AccordionSummary>

                    {/* Sheet Details */}
                    <AccordionDetails sx={{ p: 2, bgcolor: 'background.default' }}>
                      {/* Row Statistics */}
                      <Grid container spacing={1.5} sx={{ mb: 2 }}>
                        <Grid item xs={6} sm={3}>
                          <Paper elevation={0} sx={{ p: 1, bgcolor: 'info.lighter', border: '1px solid', borderColor: 'info.light' }}>
                            <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Source Rows</Typography>
                            <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem' }}>{sheet.source_rows}</Typography>
                          </Paper>
                        </Grid>
                        <Grid item xs={6} sm={3}>
                          <Paper elevation={0} sx={{ p: 1, bgcolor: 'info.lighter', border: '1px solid', borderColor: 'info.light' }}>
                            <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Target Rows</Typography>
                            <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem' }}>{sheet.target_rows}</Typography>
                          </Paper>
                        </Grid>
                        <Grid item xs={6} sm={3}>
                          <Paper elevation={0} sx={{ p: 1, bgcolor: 'success.lighter', border: '1px solid', borderColor: 'success.light' }}>
                            <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Identical</Typography>
                            <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem', color: 'success.main' }}>{sheet.identical_rows}</Typography>
                          </Paper>
                        </Grid>
                        <Grid item xs={6} sm={3}>
                          <Paper elevation={0} sx={{ p: 1, bgcolor: sheet.different_rows > 0 ? 'error.lighter' : 'success.lighter', border: '1px solid', borderColor: sheet.different_rows > 0 ? 'error.light' : 'success.light' }}>
                            <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Different</Typography>
                            <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem', color: sheet.different_rows > 0 ? 'error.main' : 'success.main' }}>{sheet.different_rows}</Typography>
                          </Paper>
                        </Grid>
                      </Grid>

                      {/* Column Statistics */}
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="caption" sx={{ fontWeight: 600, fontSize: '0.8rem', mb: 1, display: 'block' }}>
                          Column Analysis
                        </Typography>
                        <Grid container spacing={1}>
                          <Grid item xs={6} sm={2}>
                            <Paper elevation={0} sx={{ p: 0.75, bgcolor: 'background.paper', border: '1px solid', borderColor: 'divider' }}>
                              <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Source</Typography>
                              <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.8rem' }}>{sheet.source_cols}</Typography>
                            </Paper>
                          </Grid>
                          <Grid item xs={6} sm={2}>
                            <Paper elevation={0} sx={{ p: 0.75, bgcolor: 'background.paper', border: '1px solid', borderColor: 'divider' }}>
                              <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Target</Typography>
                              <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.8rem' }}>{sheet.target_cols}</Typography>
                            </Paper>
                          </Grid>
                          <Grid item xs={6} sm={2}>
                            <Paper elevation={0} sx={{ p: 0.75, bgcolor: 'success.lighter', border: '1px solid', borderColor: 'success.light' }}>
                              <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Exact</Typography>
                              <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.8rem', color: 'success.main' }}>{sheet.exact_match_cols}</Typography>
                            </Paper>
                          </Grid>
                          <Grid item xs={6} sm={2}>
                            <Paper elevation={0} sx={{ p: 0.75, bgcolor: 'warning.lighter', border: '1px solid', borderColor: 'warning.light' }}>
                              <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Warning</Typography>
                              <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.8rem', color: 'warning.main' }}>{sheet.warning_match_cols}</Typography>
                            </Paper>
                          </Grid>
                          <Grid item xs={6} sm={2}>
                            <Paper elevation={0} sx={{ p: 0.75, bgcolor: sheet.missing_columns && sheet.missing_columns.length > 0 ? 'error.lighter' : 'background.paper', border: '1px solid', borderColor: sheet.missing_columns && sheet.missing_columns.length > 0 ? 'error.light' : 'divider' }}>
                              <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Missing</Typography>
                              <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.8rem', color: sheet.missing_columns && sheet.missing_columns.length > 0 ? 'error.main' : 'text.primary' }}>{sheet.missing_columns?.length || 0}</Typography>
                            </Paper>
                          </Grid>
                          <Grid item xs={6} sm={2}>
                            <Paper elevation={0} sx={{ p: 0.75, bgcolor: sheet.extra_columns && sheet.extra_columns.length > 0 ? 'info.lighter' : 'background.paper', border: '1px solid', borderColor: sheet.extra_columns && sheet.extra_columns.length > 0 ? 'info.light' : 'divider' }}>
                              <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Extra</Typography>
                              <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.8rem', color: sheet.extra_columns && sheet.extra_columns.length > 0 ? 'info.main' : 'text.primary' }}>{sheet.extra_columns?.length || 0}</Typography>
                            </Paper>
                          </Grid>
                        </Grid>
                      </Box>

                      {/* Missing Columns Alert */}
                      {sheet.missing_columns && sheet.missing_columns.length > 0 && (
                        <Alert severity="error" icon={<ErrorIcon fontSize="small" />} sx={{ mb: 1, py: 0.5 }}>
                          <Typography variant="caption" sx={{ fontSize: '0.75rem', fontWeight: 600 }}>
                            Missing Columns ({sheet.missing_columns.length}): {sheet.missing_columns.join(', ')}
                          </Typography>
                        </Alert>
                      )}

                      {/* Differences Info */}
                      {sheet.different_rows > 0 && (
                        <Alert severity="info" icon={<InfoIcon fontSize="small" />} sx={{ py: 0.5 }}>
                          <Typography variant="caption" sx={{ fontSize: '0.75rem' }}>
                            {sheet.different_rows} row(s) with differences - download full report for cell-level details
                          </Typography>
                        </Alert>
                      )}
                    </AccordionDetails>
                  </Accordion>
                )
              })}
            </AccordionDetails>
          </Accordion>
        )
      })}
    </Box>
  )
}

export default BatchValidationResults
