/**
 * Validation API - Service functions for validation endpoints
 */

import apiClient from './client'
import type {
  FileValidationResponse,
  JobStatusResponse,
  JobResultResponse,
  JobHistoryItem,
} from '../types/api'

export const validationApi = {
  /**
   * Validate a single pair of Excel files
   */
  validateExcelSingle: async (
    sourceFile: File,
    targetFile: File,
    outputName: string,
    keyColumn?: string,
    metadata?: {
      category?: string
      devCycle?: string
      developer?: string
      qa?: string
      businessUser?: string
    },
    customQuery?: string  // NEW - OPTIONAL
  ): Promise<FileValidationResponse> => {
    const formData = new FormData()
    formData.append('source_file', sourceFile)
    formData.append('target_file', targetFile)
    formData.append('output_name', outputName)
    if (keyColumn) {
      formData.append('key_column', keyColumn)
    }
    if (metadata?.category) {
      formData.append('category', metadata.category)
    }
    if (metadata?.devCycle) {
      formData.append('dev_cycle', metadata.devCycle)
    }
    if (metadata?.developer) {
      formData.append('developer', metadata.developer)
    }
    if (metadata?.qa) {
      formData.append('qa', metadata.qa)
    }
    if (metadata?.businessUser) {
      formData.append('business_user', metadata.businessUser)
    }
    if (customQuery) {
      formData.append('custom_query', customQuery)
    }

    const response = await apiClient.post<FileValidationResponse>(
      '/validate/excel/single',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },

  /**
   * Validate multiple pairs of Excel files in batch
   */
  validateExcelBatch: async (
    files: File[],
    pattern?: string
  ): Promise<FileValidationResponse> => {
    const formData = new FormData()
    files.forEach((file) => {
      formData.append('files', file)
    })
    if (pattern) {
      formData.append('pattern', pattern)
    }

    const response = await apiClient.post<FileValidationResponse>(
      '/validate/excel/batch',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },

  /**
   * Validate a single pair of PDF files
   */
  validatePdfSingle: async (
    sourceFile: File,
    targetFile: File,
    outputName: string
  ): Promise<FileValidationResponse> => {
    const formData = new FormData()
    formData.append('source_file', sourceFile)
    formData.append('target_file', targetFile)
    formData.append('output_name', outputName)

    const response = await apiClient.post<FileValidationResponse>(
      '/validate/pdf/single',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },

  /**
   * Validate multiple pairs of PDF files in batch
   */
  validatePdfBatch: async (
    files: File[],
    pattern?: string
  ): Promise<FileValidationResponse> => {
    const formData = new FormData()
    files.forEach((file) => {
      formData.append('files', file)
    })
    if (pattern) {
      formData.append('pattern', pattern)
    }

    const response = await apiClient.post<FileValidationResponse>(
      '/validate/pdf/batch',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },

  /**
   * Validate a single pair of CSV files
   */
  validateCsvSingle: async (
    sourceFile: File,
    targetFile: File,
    outputName: string,
    keyColumn?: string,
    metadata?: {
      category?: string
      devCycle?: string
      developer?: string
      qa?: string
      businessUser?: string
    }
  ): Promise<FileValidationResponse> => {
    const formData = new FormData()
    formData.append('source_file', sourceFile)
    formData.append('target_file', targetFile)
    formData.append('output_name', outputName)
    if (keyColumn) {
      formData.append('key_column', keyColumn)
    }
    if (metadata?.category) {
      formData.append('category', metadata.category)
    }
    if (metadata?.devCycle) {
      formData.append('dev_cycle', metadata.devCycle)
    }
    if (metadata?.developer) {
      formData.append('developer', metadata.developer)
    }
    if (metadata?.qa) {
      formData.append('qa', metadata.qa)
    }
    if (metadata?.businessUser) {
      formData.append('business_user', metadata.businessUser)
    }

    const response = await apiClient.post<FileValidationResponse>(
      '/validate/csv/single',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },

  /**
   * Validate multiple pairs of CSV files in batch
   */
  validateCsvBatch: async (
    files: File[],
    pattern?: string
  ): Promise<FileValidationResponse> => {
    const formData = new FormData()
    files.forEach((file) => {
      formData.append('files', file)
    })
    if (pattern) {
      formData.append('pattern', pattern)
    }

    const response = await apiClient.post<FileValidationResponse>(
      '/validate/csv/batch',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },

  /**
   * Get job status
   */
  getJobStatus: async (jobId: string): Promise<JobStatusResponse> => {
    const response = await apiClient.get<JobStatusResponse>(
      `/jobs/${jobId}/status`
    )
    return response.data
  },

  /**
   * Get job result
   */
  getJobResult: async (jobId: string): Promise<JobResultResponse> => {
    const response = await apiClient.get<JobResultResponse>(
      `/jobs/${jobId}/result`
    )
    return response.data
  },

  /**
   * Download specific batch report
   */
  downloadBatchReport: async (jobId: string, reportName: string): Promise<Blob> => {
    const encodedName = encodeURIComponent(reportName)
    const response = await apiClient.get(`/jobs/${jobId}/download/${encodedName}`, {
      responseType: 'blob',
      headers: {
        'Accept': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      },
    })
    return response.data
  },

  /**
   * Download job report (index for batch, full report for single)
   */
  downloadReport: async (jobId: string): Promise<Blob> => {
    const response = await apiClient.get(`/jobs/${jobId}/download`, {
      responseType: 'blob',
      headers: {
        'Accept': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      },
    })
    return response.data
  },

  /**
   * Get job history
   */
  getJobHistory: async (limit: number = 50): Promise<JobHistoryItem[]> => {
    const response = await apiClient.get<{ jobs: JobHistoryItem[] }>(
      '/jobs',
      { params: { limit } }
    )
    return response.data.jobs
  },

  /**
   * Cancel a job
   */
  cancelJob: async (jobId: string): Promise<void> => {
    await apiClient.delete(`/jobs/${jobId}`)
  },

  /**
   * Get validation statistics
   */
  getStatistics: async (): Promise<any> => {
    const response = await apiClient.get('/stats')
    return response.data
  },

  /**
   * Get user configuration for dropdowns
   */
  getUsersConfig: async (): Promise<any> => {
    const response = await apiClient.get('/config/users')
    return response.data
  },
}
