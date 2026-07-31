/**
 * ValidationResults - Display validation results with metrics
 */

import React, { useState } from 'react'
import {
  Box,
  Typography,
  Paper,
  Grid,
  Card,
  CardContent,
  Button,
  Divider,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Alert,
} from '@mui/material'
import DownloadIcon from '@mui/icons-material/Download'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import ErrorIcon from '@mui/icons-material/Error'
import ExpandMoreIcon from '@mui/icons-material/ExpandMore'
import WarningIcon from '@mui/icons-material/Warning'
import InfoIcon from '@mui/icons-material/Info'
import { JobResultResponse } from '../../types/api'

interface ValidationResultsProps {
  result: JobResultResponse
  onDownloadReport: () => void
}

const ValidationResults: React.FC<ValidationResultsProps> = ({
  result,
  onDownloadReport,
}) => {
  const { metrics, sheet_results, defect_summary } = result
  const [expanded, setExpanded] = useState<string | false>(false)

  const handleAccordionChange = (panel: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
    setExpanded(isExpanded ? panel : false)
  }

  return (
    <Box sx={{ my: 2 }}>
      {/* Summary Metrics */}
      <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
        Validation Results
      </Typography>

      <Grid container spacing={2} sx={{ mb: 2 }}>
        <Grid item xs={6} sm={2.4}>
          <Card elevation={0} sx={{ bgcolor: 'success.lighter', border: '1px solid', borderColor: 'success.light' }}>
            <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
              <Typography color="text.secondary" gutterBottom variant="caption" sx={{ fontSize: '0.75rem' }}>
                Sheets
              </Typography>
              <Typography variant="h5" sx={{ fontWeight: 600 }}>{metrics.sheets_validated}</Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={6} sm={2.4}>
          <Card elevation={0} sx={{ bgcolor: 'info.lighter', border: '1px solid', borderColor: 'info.light' }}>
            <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
              <Typography color="text.secondary" gutterBottom variant="caption" sx={{ fontSize: '0.75rem' }}>
                Total Rows
              </Typography>
              <Typography variant="h5" sx={{ fontWeight: 600 }}>{metrics.total_rows.toLocaleString()}</Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={6} sm={2.4}>
          <Card elevation={0} sx={{ bgcolor: metrics.match_percentage >= 95 ? 'success.lighter' : 'warning.lighter', border: '1px solid', borderColor: metrics.match_percentage >= 95 ? 'success.light' : 'warning.light' }}>
            <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
              <Typography color="text.secondary" gutterBottom variant="caption" sx={{ fontSize: '0.75rem' }}>
                Match %
              </Typography>
              <Typography variant="h5" sx={{ fontWeight: 600, color: metrics.match_percentage >= 95 ? 'success.main' : 'warning.main' }}>
                {metrics.match_percentage.toFixed(1)}%
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={6} sm={2.4}>
          <Card elevation={0} sx={{ bgcolor: metrics.different_rows > 0 ? 'error.lighter' : 'success.lighter', border: '1px solid', borderColor: metrics.different_rows > 0 ? 'error.light' : 'success.light' }}>
            <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
              <Typography color="text.secondary" gutterBottom variant="caption" sx={{ fontSize: '0.75rem' }}>
                Different
              </Typography>
              <Typography variant="h5" sx={{ fontWeight: 600, color: metrics.different_rows > 0 ? 'error.main' : 'success.main' }}>
                {metrics.different_rows.toLocaleString()}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={6} sm={2.4}>
          <Card elevation={0} sx={{ bgcolor: 'primary.lighter', border: '1px solid', borderColor: 'primary.light' }}>
            <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
              <Typography color="text.secondary" gutterBottom variant="caption" sx={{ fontSize: '0.75rem' }}>
                Validation Time
              </Typography>
              <Typography variant="h5" sx={{ fontWeight: 600, color: 'primary.main' }}>
                {result.processing_seconds !== undefined && result.processing_seconds !== null
                  ? result.processing_seconds < 1
                    ? '<1s'
                    : result.processing_seconds < 60
                    ? `${result.processing_seconds.toFixed(1)}s`
                    : `${Math.floor(result.processing_seconds / 60)}m ${(result.processing_seconds % 60).toFixed(0)}s`
                  : result.duration_seconds !== undefined && result.duration_seconds !== null
                  ? result.duration_seconds < 1
                    ? '<1s'
                    : result.duration_seconds < 60
                    ? `${result.duration_seconds.toFixed(1)}s`
                    : `${Math.floor(result.duration_seconds / 60)}m ${(result.duration_seconds % 60).toFixed(0)}s`
                  : 'N/A'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Performance Info */}
      {result.processing_seconds !== undefined && result.processing_seconds !== null && metrics.total_rows > 0 && (
        <Alert severity="info" sx={{ mb: 2, py: 0.5 }}>
          <Typography variant="caption" sx={{ fontSize: '0.75rem' }}>
            <strong>Performance:</strong> Processed {metrics.total_rows.toLocaleString()} rows in {result.processing_seconds.toFixed(1)}s
            {' '}({Math.floor(metrics.total_rows / Math.max(result.processing_seconds, 0.01)).toLocaleString()} rows/sec)
          </Typography>
        </Alert>
      )}

      {/* Sheet Results - Expandable Accordions */}
      {sheet_results && sheet_results.length > 0 && (
        <Box sx={{ mb: 2 }}>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600, mb: 1.5, fontSize: '0.95rem' }}>
            Sheet-by-Sheet Results
          </Typography>
          {sheet_results.map((sheet, index) => (
            <Accordion
              key={index}
              expanded={expanded === `panel${index}`}
              onChange={handleAccordionChange(`panel${index}`)}
              elevation={0}
              sx={{
                border: '1px solid',
                borderColor: 'divider',
                borderRadius: '8px !important',
                mb: 1,
                '&:before': { display: 'none' },
                overflow: 'hidden',
              }}
            >
              <AccordionSummary
                expandIcon={<ExpandMoreIcon />}
                sx={{
                  bgcolor: 'background.default',
                  '&:hover': { bgcolor: 'action.hover' },
                  minHeight: 48,
                  '& .MuiAccordionSummary-content': { my: 0.5 },
                }}
              >
                <Box sx={{ display: 'flex', alignItems: 'center', width: '100%', gap: 2 }}>
                  <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem', flexGrow: 1 }}>
                    {sheet.name}
                  </Typography>
                  <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
                    <Chip
                      icon={<CheckCircleIcon sx={{ fontSize: 12 }} />}
                      label={`${sheet.identical_rows} Match`}
                      size="small"
                      color="success"
                      variant="outlined"
                      sx={{ height: 20, fontSize: '0.7rem' }}
                    />
                    <Chip
                      icon={<ErrorIcon sx={{ fontSize: 12 }} />}
                      label={`${sheet.different_rows} Diff`}
                      size="small"
                      color={sheet.different_rows > 0 ? 'error' : 'default'}
                      variant="outlined"
                      sx={{ height: 20, fontSize: '0.7rem' }}
                    />
                    <Typography
                      variant="body2"
                      sx={{
                        fontWeight: 700,
                        fontSize: '0.85rem',
                        minWidth: 50,
                        textAlign: 'right',
                        color: sheet.match_percentage >= 95 ? 'success.main' : sheet.match_percentage >= 70 ? 'warning.main' : 'error.main'
                      }}
                    >
                      {sheet.match_percentage.toFixed(1)}%
                    </Typography>
                  </Box>
                </Box>
              </AccordionSummary>
              <AccordionDetails sx={{ p: 2, bgcolor: 'background.paper' }}>
                {/* Row Statistics */}
                <Grid container spacing={1.5} sx={{ mb: 2 }}>
                  <Grid item xs={6} sm={3}>
                    <Paper elevation={0} sx={{ p: 1.5, bgcolor: 'info.lighter', border: '1px solid', borderColor: 'info.light' }}>
                      <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>Source Rows</Typography>
                      <Typography variant="h6" sx={{ fontWeight: 600, fontSize: '1rem' }}>{sheet.source_rows}</Typography>
                    </Paper>
                  </Grid>
                  <Grid item xs={6} sm={3}>
                    <Paper elevation={0} sx={{ p: 1.5, bgcolor: 'info.lighter', border: '1px solid', borderColor: 'info.light' }}>
                      <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>Target Rows</Typography>
                      <Typography variant="h6" sx={{ fontWeight: 600, fontSize: '1rem' }}>{sheet.target_rows}</Typography>
                    </Paper>
                  </Grid>
                  <Grid item xs={6} sm={3}>
                    <Paper elevation={0} sx={{ p: 1.5, bgcolor: 'success.lighter', border: '1px solid', borderColor: 'success.light' }}>
                      <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>Identical</Typography>
                      <Typography variant="h6" sx={{ fontWeight: 600, fontSize: '1rem', color: 'success.main' }}>{sheet.identical_rows}</Typography>
                    </Paper>
                  </Grid>
                  <Grid item xs={6} sm={3}>
                    <Paper elevation={0} sx={{ p: 1.5, bgcolor: 'error.lighter', border: '1px solid', borderColor: 'error.light' }}>
                      <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>Different</Typography>
                      <Typography variant="h6" sx={{ fontWeight: 600, fontSize: '1rem', color: 'error.main' }}>{sheet.different_rows}</Typography>
                    </Paper>
                  </Grid>
                </Grid>

                {/* Column Analysis */}
                <Box sx={{ mb: 2 }}>
                  <Typography variant="caption" sx={{ fontWeight: 600, fontSize: '0.8rem', mb: 1, display: 'block' }}>
                    Column Analysis
                  </Typography>

                  {/* Column Statistics */}
                  <Grid container spacing={1} sx={{ mb: 1.5 }}>
                    <Grid item xs={6} sm={2}>
                      <Paper elevation={0} sx={{ p: 1, bgcolor: 'background.default', border: '1px solid', borderColor: 'divider' }}>
                        <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Source</Typography>
                        <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem' }}>{sheet.source_cols}</Typography>
                      </Paper>
                    </Grid>
                    <Grid item xs={6} sm={2}>
                      <Paper elevation={0} sx={{ p: 1, bgcolor: 'background.default', border: '1px solid', borderColor: 'divider' }}>
                        <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Target</Typography>
                        <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem' }}>{sheet.target_cols}</Typography>
                      </Paper>
                    </Grid>
                    <Grid item xs={6} sm={2}>
                      <Paper elevation={0} sx={{ p: 1, bgcolor: 'success.lighter', border: '1px solid', borderColor: 'success.light' }}>
                        <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Exact</Typography>
                        <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem', color: 'success.main' }}>{sheet.exact_match_cols}</Typography>
                      </Paper>
                    </Grid>
                    <Grid item xs={6} sm={2}>
                      <Paper elevation={0} sx={{ p: 1, bgcolor: 'warning.lighter', border: '1px solid', borderColor: 'warning.light' }}>
                        <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Warning</Typography>
                        <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem', color: 'warning.main' }}>{sheet.warning_match_cols}</Typography>
                      </Paper>
                    </Grid>
                    <Grid item xs={6} sm={2}>
                      <Paper elevation={0} sx={{ p: 1, bgcolor: sheet.missing_columns.length > 0 ? 'error.lighter' : 'background.default', border: '1px solid', borderColor: sheet.missing_columns.length > 0 ? 'error.light' : 'divider' }}>
                        <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Missing</Typography>
                        <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem', color: sheet.missing_columns.length > 0 ? 'error.main' : 'text.primary' }}>{sheet.missing_columns.length}</Typography>
                      </Paper>
                    </Grid>
                    <Grid item xs={6} sm={2}>
                      <Paper elevation={0} sx={{ p: 1, bgcolor: sheet.extra_columns.length > 0 ? 'info.lighter' : 'background.default', border: '1px solid', borderColor: sheet.extra_columns.length > 0 ? 'info.light' : 'divider' }}>
                        <Typography variant="caption" sx={{ fontSize: '0.7rem', color: 'text.secondary' }}>Extra</Typography>
                        <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.85rem', color: sheet.extra_columns.length > 0 ? 'info.main' : 'text.primary' }}>{sheet.extra_columns.length}</Typography>
                      </Paper>
                    </Grid>
                  </Grid>

                  {/* Column Warnings */}
                  {sheet.missing_columns.length > 0 && (
                    <Alert severity="error" icon={<ErrorIcon fontSize="small" />} sx={{ mb: 1, py: 0.5 }}>
                      <Typography variant="caption" sx={{ fontWeight: 600, fontSize: '0.75rem' }}>
                        Missing Columns ({sheet.missing_columns.length}): Present in source but not in target
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap', mt: 0.5 }}>
                        {sheet.missing_columns.map((col, i) => (
                          <Chip key={i} label={col} size="small" color="error" variant="outlined" sx={{ height: 18, fontSize: '0.7rem' }} />
                        ))}
                      </Box>
                    </Alert>
                  )}
                  {sheet.extra_columns.length > 0 && (
                    <Alert severity="warning" icon={<WarningIcon fontSize="small" />} sx={{ mb: 1, py: 0.5 }}>
                      <Typography variant="caption" sx={{ fontWeight: 600, fontSize: '0.75rem' }}>
                        Extra Columns ({sheet.extra_columns.length}): Present in target but not in source
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap', mt: 0.5 }}>
                        {sheet.extra_columns.map((col, i) => (
                          <Chip key={i} label={col} size="small" color="warning" variant="outlined" sx={{ height: 18, fontSize: '0.7rem' }} />
                        ))}
                      </Box>
                    </Alert>
                  )}
                  {sheet.missing_columns.length === 0 && sheet.extra_columns.length === 0 && (
                    <Alert severity="success" icon={<CheckCircleIcon fontSize="small" />} sx={{ py: 0.5 }}>
                      <Typography variant="caption" sx={{ fontSize: '0.75rem' }}>
                        ✅ All columns matched perfectly ({sheet.exact_match_cols} exact matches)
                      </Typography>
                    </Alert>
                  )}
                </Box>

                {/* Sample Differences Table */}
                {sheet.sample_differences && sheet.sample_differences.length > 0 && (
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="caption" sx={{ fontWeight: 600, fontSize: '0.8rem', mb: 1, display: 'block' }}>
                      📊 Sample Differences (First {sheet.sample_differences.length} of {sheet.different_rows})
                    </Typography>
                    <TableContainer component={Paper} elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
                      <Table size="small">
                        <TableHead>
                          <TableRow sx={{ bgcolor: 'error.lighter' }}>
                            <TableCell sx={{ fontWeight: 600, fontSize: '0.75rem', width: '10%' }}>Row #</TableCell>
                            <TableCell sx={{ fontWeight: 600, fontSize: '0.75rem', width: '20%' }}>Column</TableCell>
                            <TableCell sx={{ fontWeight: 600, fontSize: '0.75rem', width: '35%' }}>Source Value</TableCell>
                            <TableCell sx={{ fontWeight: 600, fontSize: '0.75rem', width: '35%' }}>Target Value</TableCell>
                          </TableRow>
                        </TableHead>
                        <TableBody>
                          {sheet.sample_differences.map((diff, idx) => (
                            <TableRow key={idx} hover>
                              <TableCell sx={{ fontSize: '0.75rem' }}>{diff.row_number}</TableCell>
                              <TableCell sx={{ fontSize: '0.75rem', fontWeight: 500 }}>{diff.column}</TableCell>
                              <TableCell sx={{ fontSize: '0.75rem', bgcolor: '#fef3c7', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                {diff.source_value || <em style={{ color: '#999' }}>empty</em>}
                              </TableCell>
                              <TableCell sx={{ fontSize: '0.75rem', bgcolor: '#fee2e2', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                {diff.target_value || <em style={{ color: '#999' }}>empty</em>}
                              </TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    </TableContainer>
                    <Typography variant="caption" sx={{ fontSize: '0.7rem', display: 'block', mt: 1, fontStyle: 'italic', color: 'text.secondary' }}>
                      💡 Showing sample only. Download full report for all {sheet.different_rows} differences with cell highlighting
                    </Typography>
                  </Box>
                )}

                {/* Difference Summary - If no sample data */}
                {(!sheet.sample_differences || sheet.sample_differences.length === 0) && sheet.different_rows > 0 && (
                  <Alert severity="info" icon={<InfoIcon fontSize="small" />} sx={{ py: 0.5 }}>
                    <Typography variant="caption" sx={{ fontSize: '0.75rem', fontWeight: 600 }}>
                      📊 Detailed Differences
                    </Typography>
                    <Typography variant="caption" sx={{ fontSize: '0.7rem', display: 'block', mt: 0.5 }}>
                      • {sheet.different_rows} rows have data differences
                      {sheet.missing_rows > 0 && ` • ${sheet.missing_rows} rows missing in target`}
                      {sheet.extra_rows > 0 && ` • ${sheet.extra_rows} extra rows in target`}
                    </Typography>
                    <Typography variant="caption" sx={{ fontSize: '0.7rem', display: 'block', mt: 0.5, fontStyle: 'italic' }}>
                      Download full report to see all row-by-row differences with highlighted cells
                    </Typography>
                  </Alert>
                )}
              </AccordionDetails>
            </Accordion>
          ))}
        </Box>
      )}

      {/* Defect Summary */}
      {defect_summary && (
        <Paper sx={{ mb: 3, p: 2 }}>
          <Typography variant="h6" gutterBottom>
            Defect Summary
          </Typography>
          <Divider sx={{ mb: 2 }} />

          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" color="text.secondary">
              Primary Issue:
            </Typography>
            <Typography variant="body1">{defect_summary.primary_issue}</Typography>
          </Box>

          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" color="text.secondary">
              Severity:
            </Typography>
            <Chip
              label={defect_summary.severity}
              color={defect_summary.severity === 'High' ? 'error' : 'warning'}
              size="small"
            />
          </Box>

          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" color="text.secondary">
              Impact:
            </Typography>
            <Typography variant="body1">{defect_summary.impact}</Typography>
          </Box>

          {defect_summary.root_cause && (
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" color="text.secondary">
                Root Cause:
              </Typography>
              <Typography variant="body1">{defect_summary.root_cause}</Typography>
            </Box>
          )}

          {defect_summary.affected_sheets && (
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" color="text.secondary">
                Affected Sheets:
              </Typography>
              <Typography variant="body1">{defect_summary.affected_sheets}</Typography>
            </Box>
          )}

          {defect_summary.mismatch_reasons && defect_summary.mismatch_reasons.length > 0 && (
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                Reasons for Mismatch:
              </Typography>
              <Box component="ul" sx={{ m: 0, pl: 2 }}>
                {defect_summary.mismatch_reasons.map((reason, index) => (
                  <li key={index}>
                    <Typography variant="body2">{reason}</Typography>
                  </li>
                ))}
              </Box>
            </Box>
          )}

          {defect_summary.missing_columns.length > 0 && (
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" color="text.secondary">
                Missing Columns:
              </Typography>
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mt: 1 }}>
                {defect_summary.missing_columns.map((col) => (
                  <Chip key={col} label={col} size="small" color="error" variant="outlined" />
                ))}
              </Box>
            </Box>
          )}

          {defect_summary.extra_columns.length > 0 && (
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" color="text.secondary">
                Extra Columns:
              </Typography>
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mt: 1 }}>
                {defect_summary.extra_columns.map((col) => (
                  <Chip key={col} label={col} size="small" color="warning" variant="outlined" />
                ))}
              </Box>
            </Box>
          )}

          {defect_summary.action_items.length > 0 && (
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                Action Items:
              </Typography>
              <Box component="ul" sx={{ m: 0, pl: 2 }}>
                {defect_summary.action_items.map((item, index) => (
                  <li key={index}>
                    <Typography variant="body2">{item}</Typography>
                  </li>
                ))}
              </Box>
            </Box>
          )}

          {defect_summary.defect_template && (
            <Box>
              <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                Ready-to-Use Defect Template:
              </Typography>
              <Paper
                elevation={0}
                sx={{
                  p: 2,
                  bgcolor: '#f5f5f5',
                  border: '1px solid',
                  borderColor: 'divider',
                  borderRadius: 1,
                  fontFamily: 'monospace',
                  fontSize: '0.75rem',
                  whiteSpace: 'pre-wrap',
                  maxHeight: 300,
                  overflow: 'auto',
                }}
              >
                {defect_summary.defect_template}
              </Paper>
              <Button
                size="small"
                variant="outlined"
                sx={{ mt: 1 }}
                onClick={() => {
                  navigator.clipboard.writeText(defect_summary.defect_template || '')
                  alert('Defect template copied to clipboard!')
                }}
              >
                Copy to Clipboard
              </Button>
            </Box>
          )}
        </Paper>
      )}

      {/* Download Button */}
      <Button
        variant="contained"
        startIcon={<DownloadIcon />}
        onClick={onDownloadReport}
        size="medium"
        fullWidth
        sx={{
          py: 1.25,
          fontSize: '0.9rem',
          fontWeight: 600,
        }}
      >
        Download Full Report
      </Button>
    </Box>
  )
}

export default ValidationResults
