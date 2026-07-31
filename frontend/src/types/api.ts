/**
 * API Types - TypeScript interfaces for API requests/responses
 */

export enum JobStatus {
  QUEUED = 'queued',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled',
}

export interface FileValidationResponse {
  job_id: string
  status: string
  message: string
  pairs_detected?: number
}

export interface JobStatusResponse {
  job_id: string
  status: JobStatus
  progress: number
  message: string
  created_at?: string
  updated_at?: string
  error?: string
}

export interface ValidationMetrics {
  sheets_validated: number
  total_rows: number
  identical_rows: number
  different_rows: number
  match_percentage: number
  missing_columns: number
  extra_columns: number
}

export interface RowDifference {
  row_number: number
  column: string
  source_value: string
  target_value: string
  difference_type: string
}

export interface SheetResult {
  name: string
  pair_name?: string
  source_rows: number
  target_rows: number
  identical_rows: number
  different_rows: number
  match_percentage: number
  missing_columns: string[]
  extra_columns: string[]
  source_cols: number
  target_cols: number
  exact_match_cols: number
  warning_match_cols: number
  missing_rows: number
  extra_rows: number
  sample_differences: RowDifference[]
}

export interface DefectSummary {
  primary_issue: string
  severity: string
  impact: string
  root_cause?: string
  affected_sheets?: string
  mismatch_reasons: string[]
  missing_columns: string[]
  action_items: string[]
}

export interface JobResultResponse {
  job_id: string
  status: JobStatus
  type: string
  created_at: string
  completed_at?: string
  metrics: ValidationMetrics
  sheet_results: SheetResult[]
  defect_summary?: DefectSummary
  report_path?: string
}

export interface JobHistoryItem {
  job_id: string
  validation_type: string
  status: string
  created_at: string
  completed_at?: string
  match_percentage?: number
  sheets_validated?: number
  report_filename?: string
  source_filename?: string
  target_filename?: string
  error?: string
  metadata?: {
    category?: string
    dev_cycle?: string
    developer?: string
    qa?: string
    business_user?: string
  }
}
