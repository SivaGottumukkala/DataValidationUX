/**
 * Simple V2 Test Page - Minimal implementation to test V2 integration
 */

import React, { useState } from 'react'
import { Container, Typography, Box, Button, TextField, Alert } from '@mui/material'

const TestV2: React.FC = () => {
  const [sourceFile, setSourceFile] = useState<File | null>(null)
  const [targetFile, setTargetFile] = useState<File | null>(null)
  const [result, setResult] = useState<string>('')
  const [error, setError] = useState<string>('')

  const handleSubmit = async () => {
    console.log('[TestV2] Starting submission')

    if (!sourceFile || !targetFile) {
      setError('Please select both files')
      return
    }

    setError('')
    setResult('Submitting...')

    try {
      const formData = new FormData()
      formData.append('source_file', sourceFile)
      formData.append('target_file', targetFile)
      formData.append('output_name', 'test_validation')
      formData.append('config_mode', 'fast')
      formData.append('category', '')
      formData.append('dev_cycle', '')
      formData.append('developer', '')
      formData.append('qa', '')
      formData.append('business_user', '')

      console.log('[TestV2] Calling API...')

      const res = await fetch('http://localhost:8000/api/validate/v2', {
        method: 'POST',
        body: formData,
      })

      console.log('[TestV2] Response status:', res.status)

      if (!res.ok) {
        const errorData = await res.json()
        console.error('[TestV2] Error:', errorData)
        throw new Error(errorData.detail || 'Validation failed')
      }

      const data = await res.json()
      console.log('[TestV2] Success:', data)

      setResult(`Success! Job ID: ${data.job_id}\nMessage: ${data.message}`)
    } catch (err: any) {
      console.error('[TestV2] Exception:', err)
      setError(err.message)
    }
  }

  return (
    <Container maxWidth="md" sx={{ py: 4 }}>
      <Typography variant="h4" gutterBottom>
        V2 Integration Test Page
      </Typography>

      <Box sx={{ my: 3 }}>
        <Typography variant="body2" gutterBottom>
          This is a minimal test page to verify V2 API integration works.
        </Typography>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {result && (
        <Alert severity="success" sx={{ mb: 2 }}>
          {result}
        </Alert>
      )}

      <Box sx={{ my: 2 }}>
        <Typography variant="subtitle2" gutterBottom>
          Source File:
        </Typography>
        <input
          type="file"
          onChange={(e) => setSourceFile(e.target.files?.[0] || null)}
          accept=".xlsx,.xls,.csv"
        />
      </Box>

      <Box sx={{ my: 2 }}>
        <Typography variant="subtitle2" gutterBottom>
          Target File:
        </Typography>
        <input
          type="file"
          onChange={(e) => setTargetFile(e.target.files?.[0] || null)}
          accept=".xlsx,.xls,.csv"
        />
      </Box>

      <Button
        variant="contained"
        onClick={handleSubmit}
        disabled={!sourceFile || !targetFile}
        sx={{ mt: 2 }}
      >
        Test V2 Validation
      </Button>

      <Box sx={{ mt: 3, p: 2, bgcolor: 'grey.100', borderRadius: 1 }}>
        <Typography variant="caption" component="pre" sx={{ whiteSpace: 'pre-wrap' }}>
          Test Files Location:
          {'\n'}C:\MyProjects\DataValidationUX\backend\test_source.xlsx
          {'\n'}C:\MyProjects\DataValidationUX\backend\test_target.xlsx
        </Typography>
      </Box>
    </Container>
  )
}

export default TestV2
