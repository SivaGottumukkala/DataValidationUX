import React from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { ThemeProvider, CssBaseline } from '@mui/material'
import theme from './theme'
import AppLayout from './components/layout/AppLayout'
import Dashboard from './pages/Dashboard'
import EnhancedDashboard from './pages/EnhancedDashboard'
import ExecutiveDashboard from './pages/ExecutiveDashboard'
import ExcelSingleValidation from './pages/ExcelSingleValidation'
import ExcelBatchValidation from './pages/ExcelBatchValidation'
import CsvSingleValidation from './pages/CsvSingleValidation'
import CsvBatchValidation from './pages/CsvBatchValidation'
import PdfValidation from './pages/PdfValidation'
import DatabaseValidation from './pages/DatabaseValidation'
import ValidationHistory from './pages/ValidationHistory'
import TestV2 from './pages/TestV2'

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<AppLayout />}>
            <Route index element={<Dashboard />} />
            <Route path="enhanced-dashboard" element={<EnhancedDashboard />} />
            <Route path="reports-metrics" element={<ExecutiveDashboard />} />
            <Route path="excel-single" element={<ExcelSingleValidation />} />
            <Route path="excel-batch" element={<ExcelBatchValidation />} />
            <Route path="csv-single" element={<CsvSingleValidation />} />
            <Route path="csv-batch" element={<CsvBatchValidation />} />
            <Route path="pdf-single" element={<PdfValidation />} />
            <Route path="database-validation" element={<DatabaseValidation />} />
            <Route path="history" element={<ValidationHistory />} />
            <Route path="test-v2" element={<TestV2 />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </ThemeProvider>
  )
}

export default App
