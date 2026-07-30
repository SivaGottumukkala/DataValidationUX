# UI Architecture - Data Validation UX

**Project:** Data Validation UX - Phase 7 Frontend  
**Version:** 1.0  
**Date:** 2026-07-29  
**Status:** 🎨 Architecture Design

---

## 🎯 Overview

This document defines the React frontend architecture that will wrap all existing CLI validation tools (Phase 2) into a web interface (Phase 7 from WBS.md).

---

## 🏗️ Technology Stack

### Frontend Core
- **Framework:** React 18.2+ with TypeScript 5.0+
- **Build Tool:** Vite 5.0+
- **Package Manager:** npm

### UI & Styling
- **UI Library:** Material-UI (MUI) v5
- **Icons:** @mui/icons-material
- **Styling:** Emotion (CSS-in-JS, included with MUI)
- **Responsive:** MUI Grid system + useMediaQuery

### Routing & State
- **Routing:** React Router v6
- **State Management:** Zustand (lightweight, simple)
- **Form Handling:** React Hook Form
- **API Client:** Axios

### File Handling
- **File Upload:** react-dropzone
- **File Downloads:** FileSaver.js

### Data & Async
- **Data Fetching:** TanStack Query (React Query v5)
- **Real-time Updates:** Polling (WebSocket optional later)

---

## 📁 Project Structure

```
frontend/
├── public/
│   ├── favicon.ico
│   └── index.html
├── src/
│   ├── api/
│   │   ├── client.ts                 # Axios instance config
│   │   └── endpoints.ts              # API endpoint definitions
│   │
│   ├── components/
│   │   ├── common/
│   │   │   ├── LoadingSpinner.tsx
│   │   │   ├── ErrorDisplay.tsx
│   │   │   ├── ConfirmDialog.tsx
│   │   │   └── PageHeader.tsx
│   │   │
│   │   ├── file/
│   │   │   ├── FileUploadZone.tsx    # Drag & drop upload
│   │   │   ├── FileList.tsx          # Display uploaded files
│   │   │   └── FilePairMatcher.tsx   # Show matched file pairs
│   │   │
│   │   ├── validation/
│   │   │   ├── ValidationForm.tsx    # Form for validation params
│   │   │   ├── ValidationProgress.tsx # Progress bar/status
│   │   │   ├── ValidationResults.tsx  # Display results
│   │   │   └── ResultsTable.tsx      # Tabular results
│   │   │
│   │   ├── defect/
│   │   │   ├── DefectSummary.tsx     # Display DEFECT SUMMARY
│   │   │   ├── RootCauseDisplay.tsx  # Show root cause analysis
│   │   │   └── TicketTemplate.tsx    # Copy-ready defect template
│   │   │
│   │   └── layout/
│   │       ├── AppLayout.tsx         # Main app layout
│   │       ├── Navbar.tsx            # Top navigation
│   │       ├── Sidebar.tsx           # Side navigation (optional)
│   │       └── Footer.tsx            # Footer
│   │
│   ├── pages/
│   │   ├── Dashboard.tsx             # Home dashboard
│   │   ├── ExcelSingleValidation.tsx # Excel single file
│   │   ├── ExcelBatchValidation.tsx  # Excel batch
│   │   ├── PDFSingleValidation.tsx   # PDF single file
│   │   ├── PDFBatchValidation.tsx    # PDF batch
│   │   ├── ValidationHistory.tsx     # History page
│   │   ├── JobDetails.tsx            # Individual job details
│   │   └── NotFound.tsx              # 404 page
│   │
│   ├── hooks/
│   │   ├── useFileUpload.ts          # File upload logic
│   │   ├── useValidation.ts          # Validation API calls
│   │   ├── useJobStatus.ts           # Job status polling
│   │   └── useDownload.ts            # File download logic
│   │
│   ├── store/
│   │   ├── validationStore.ts        # Validation state (Zustand)
│   │   └── uiStore.ts                # UI state (theme, sidebar, etc.)
│   │
│   ├── types/
│   │   ├── api.types.ts              # API request/response types
│   │   ├── validation.types.ts       # Validation types
│   │   └── job.types.ts              # Job types
│   │
│   ├── utils/
│   │   ├── formatters.ts             # Data formatters
│   │   ├── validators.ts             # Input validators
│   │   ├── fileHelpers.ts            # File utility functions
│   │   └── constants.ts              # App constants
│   │
│   ├── App.tsx                       # Root component
│   ├── main.tsx                      # Entry point
│   ├── router.tsx                    # Route definitions
│   └── theme.ts                      # MUI theme config
│
├── .env.development                  # Dev environment variables
├── .env.production                   # Prod environment variables
├── .eslintrc.json                    # ESLint config
├── .prettierrc                       # Prettier config
├── tsconfig.json                     # TypeScript config
├── vite.config.ts                    # Vite config
└── package.json                      # Dependencies
```

---

## 🎨 Component Architecture

### Component Hierarchy

```
App
├── AppLayout
│   ├── Navbar
│   │   ├── Logo
│   │   ├── Navigation Links
│   │   └── User Menu (future)
│   │
│   ├── Main Content (React Router Outlet)
│   │   │
│   │   ├── Dashboard
│   │   │   ├── StatsCards
│   │   │   ├── RecentValidations
│   │   │   └── QuickActions
│   │   │
│   │   ├── ExcelSingleValidation
│   │   │   ├── PageHeader
│   │   │   ├── FileUploadZone (x2)
│   │   │   ├── ValidationForm
│   │   │   ├── ValidationProgress
│   │   │   ├── ValidationResults
│   │   │   └── DefectSummary
│   │   │
│   │   ├── ExcelBatchValidation
│   │   │   ├── PageHeader
│   │   │   ├── FileUploadZone (multiple)
│   │   │   ├── FilePairMatcher
│   │   │   ├── ValidationProgress
│   │   │   └── ResultsTable
│   │   │
│   │   ├── PDFSingleValidation
│   │   │   └── (Similar to Excel Single)
│   │   │
│   │   ├── PDFBatchValidation
│   │   │   └── (Similar to Excel Batch)
│   │   │
│   │   ├── ValidationHistory
│   │   │   ├── FilterBar
│   │   │   ├── HistoryTable
│   │   │   └── Pagination
│   │   │
│   │   └── JobDetails
│   │       ├── JobInfo
│   │       ├── ValidationResults
│   │       ├── DefectSummary
│   │       └── DownloadButton
│   │
│   └── Footer
│       └── Copyright & Links
```

---

## 🔄 State Management Strategy

### Zustand Stores

#### 1. Validation Store (`validationStore.ts`)

```typescript
interface ValidationState {
  // Current validation job
  currentJob: Job | null;
  
  // Job history
  jobs: Job[];
  
  // Actions
  setCurrentJob: (job: Job) => void;
  addJob: (job: Job) => void;
  updateJob: (jobId: string, updates: Partial<Job>) => void;
  clearCurrentJob: () => void;
}
```

#### 2. UI Store (`uiStore.ts`)

```typescript
interface UIState {
  // Theme
  theme: 'light' | 'dark';
  
  // Navigation
  sidebarOpen: boolean;
  
  // Actions
  toggleTheme: () => void;
  toggleSidebar: () => void;
}
```

### React Query for Server State

- All API calls use React Query
- Automatic caching
- Background refetching
- Optimistic updates

---

## 🔌 API Integration

### Backend API Structure

```
FastAPI Backend (Port 8000)
├── /api/validate/excel/single     POST
├── /api/validate/excel/batch      POST
├── /api/validate/pdf/single       POST
├── /api/validate/pdf/batch        POST
├── /api/jobs/{jobId}/status       GET
├── /api/jobs/{jobId}/result       GET
├── /api/jobs/{jobId}/download     GET
└── /api/jobs                      GET (history)
```

### API Client Setup

```typescript
// api/client.ts
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5 minutes for large files
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token here if needed
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle errors globally
    return Promise.reject(error);
  }
);
```

### API Endpoints Module

```typescript
// api/endpoints.ts
import { apiClient } from './client';

export const validationAPI = {
  // Excel Single
  validateExcelSingle: (formData: FormData) =>
    apiClient.post('/api/validate/excel/single', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),

  // Excel Batch
  validateExcelBatch: (formData: FormData) =>
    apiClient.post('/api/validate/excel/batch', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),

  // PDF Single
  validatePDFSingle: (formData: FormData) =>
    apiClient.post('/api/validate/pdf/single', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),

  // PDF Batch
  validatePDFBatch: (formData: FormData) =>
    apiClient.post('/api/validate/pdf/batch', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),

  // Job Status
  getJobStatus: (jobId: string) =>
    apiClient.get(`/api/jobs/${jobId}/status`),

  // Job Result
  getJobResult: (jobId: string) =>
    apiClient.get(`/api/jobs/${jobId}/result`),

  // Download Report
  downloadReport: (jobId: string) =>
    apiClient.get(`/api/jobs/${jobId}/download`, {
      responseType: 'blob',
    }),

  // Job History
  getJobHistory: (limit = 50) =>
    apiClient.get('/api/jobs', { params: { limit } }),
};
```

---

## 🎣 Custom Hooks

### 1. useFileUpload

```typescript
// hooks/useFileUpload.ts
export const useFileUpload = () => {
  const [files, setFiles] = useState<File[]>([]);
  const [errors, setErrors] = useState<string[]>([]);

  const addFiles = (newFiles: File[]) => {
    // Validate file types
    // Check file sizes
    // Add to state
  };

  const removeFile = (index: number) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const clearFiles = () => {
    setFiles([]);
    setErrors([]);
  };

  return { files, errors, addFiles, removeFile, clearFiles };
};
```

### 2. useValidation

```typescript
// hooks/useValidation.ts
export const useValidation = () => {
  const mutation = useMutation({
    mutationFn: (data: { type: string; formData: FormData }) => {
      switch (data.type) {
        case 'excel-single':
          return validationAPI.validateExcelSingle(data.formData);
        // ... other cases
      }
    },
    onSuccess: (response) => {
      // Handle success
    },
    onError: (error) => {
      // Handle error
    },
  });

  return mutation;
};
```

### 3. useJobStatus

```typescript
// hooks/useJobStatus.ts
export const useJobStatus = (jobId: string | null) => {
  return useQuery({
    queryKey: ['jobStatus', jobId],
    queryFn: () => validationAPI.getJobStatus(jobId!),
    enabled: !!jobId,
    refetchInterval: (data) => {
      // Poll every 2 seconds if job is in progress
      return data?.status === 'processing' ? 2000 : false;
    },
  });
};
```

---

## 🎨 Theme Configuration

### MUI Theme

```typescript
// theme.ts
import { createTheme } from '@mui/material/styles';

export const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2', // Blue
      light: '#42a5f5',
      dark: '#1565c0',
    },
    secondary: {
      main: '#dc004e', // Red
    },
    success: {
      main: '#4caf50', // Green
    },
    warning: {
      main: '#ff9800', // Orange
    },
    error: {
      main: '#f44336', // Red
    },
    background: {
      default: '#f5f5f5',
      paper: '#ffffff',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    h4: {
      fontWeight: 600,
    },
    h5: {
      fontWeight: 600,
    },
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          textTransform: 'none', // Remove uppercase
          borderRadius: 8,
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        },
      },
    },
  },
});
```

---

## 🛣️ Routing Structure

```typescript
// router.tsx
import { createBrowserRouter } from 'react-router-dom';

export const router = createBrowserRouter([
  {
    path: '/',
    element: <AppLayout />,
    children: [
      {
        index: true,
        element: <Dashboard />,
      },
      {
        path: 'excel',
        children: [
          {
            path: 'single',
            element: <ExcelSingleValidation />,
          },
          {
            path: 'batch',
            element: <ExcelBatchValidation />,
          },
        ],
      },
      {
        path: 'pdf',
        children: [
          {
            path: 'single',
            element: <PDFSingleValidation />,
          },
          {
            path: 'batch',
            element: <PDFBatchValidation />,
          },
        ],
      },
      {
        path: 'history',
        element: <ValidationHistory />,
      },
      {
        path: 'jobs/:jobId',
        element: <JobDetails />,
      },
      {
        path: '*',
        element: <NotFound />,
      },
    ],
  },
]);
```

---

## 📊 Data Flow

### Validation Flow (Example: Excel Single)

```
1. User uploads files (FileUploadZone)
   ↓
2. Files stored in local state
   ↓
3. User fills form (ValidationForm)
   ↓
4. User clicks "Validate" button
   ↓
5. useValidation hook calls API
   ↓
6. FormData sent to FastAPI
   ↓
7. Backend returns job ID
   ↓
8. Store job ID in Zustand
   ↓
9. useJobStatus starts polling
   ↓
10. ValidationProgress shows progress
   ↓
11. Job completes
   ↓
12. Fetch and display results
   ↓
13. Show download button
```

---

## 🔐 Error Handling Strategy

### API Errors

```typescript
// utils/errorHandler.ts
export const handleAPIError = (error: any) => {
  if (error.response) {
    // Server responded with error
    return {
      message: error.response.data.detail || 'Server error',
      status: error.response.status,
    };
  } else if (error.request) {
    // Request made but no response
    return {
      message: 'No response from server',
      status: 0,
    };
  } else {
    // Something else happened
    return {
      message: error.message || 'Unknown error',
      status: -1,
    };
  }
};
```

### Error Display Component

```typescript
// components/common/ErrorDisplay.tsx
export const ErrorDisplay: React.FC<{ error: string }> = ({ error }) => {
  return (
    <Alert severity="error" sx={{ mt: 2 }}>
      <AlertTitle>Error</AlertTitle>
      {error}
    </Alert>
  );
};
```

---

## 🎭 Loading States

### Loading Spinner

```typescript
// components/common/LoadingSpinner.tsx
export const LoadingSpinner: React.FC<{ message?: string }> = ({ message }) => {
  return (
    <Box display="flex" flexDirection="column" alignItems="center" p={4}>
      <CircularProgress />
      {message && <Typography mt={2}>{message}</Typography>}
    </Box>
  );
};
```

### Progress Bar

```typescript
// components/validation/ValidationProgress.tsx
export const ValidationProgress: React.FC<{ progress: number; message: string }> = 
  ({ progress, message }) => {
    return (
      <Box sx={{ width: '100%', mt: 2 }}>
        <LinearProgress variant="determinate" value={progress} />
        <Typography variant="body2" color="text.secondary" mt={1}>
          {message} ({progress}%)
        </Typography>
      </Box>
    );
  };
```

---

## 📱 Responsive Design

### Breakpoints (MUI default)

- xs: 0px
- sm: 600px
- md: 900px
- lg: 1200px
- xl: 1536px

### Mobile-First Approach

```typescript
// Example responsive component
<Box
  sx={{
    display: 'flex',
    flexDirection: { xs: 'column', md: 'row' },
    gap: 2,
  }}
>
  {/* Content */}
</Box>
```

---

## 🧪 Testing Strategy

### Unit Tests
- Jest + React Testing Library
- Test individual components
- Test custom hooks

### Integration Tests
- Test user flows
- Test API integration

### E2E Tests (Optional)
- Playwright or Cypress
- Test complete workflows

---

## 🚀 Build & Deployment

### Development

```bash
npm run dev
# Runs on http://localhost:3000
```

### Production Build

```bash
npm run build
# Outputs to dist/
```

### Environment Variables

```bash
# .env.development
VITE_API_BASE_URL=http://localhost:8000

# .env.production
VITE_API_BASE_URL=https://api.yourcompany.com
```

---

## 📋 Component Specifications

### FileUploadZone

**Props:**
- `accept`: string (file types)
- `multiple`: boolean
- `onFilesAdded`: (files: File[]) => void
- `maxSize`: number (bytes)

**Features:**
- Drag & drop
- Click to browse
- File validation
- Error messages
- File preview list

---

### ValidationResults

**Props:**
- `results`: ValidationResult
- `onDownload`: () => void

**Displays:**
- Summary statistics
- Sheets/pages validated
- Row counts
- Match percentages
- Defect summary (if available)
- Download button

---

### DefectSummary

**Props:**
- `defectData`: DefectSummaryData

**Displays:**
- Primary issue
- Critical findings table
- "WHY" explanation
- Severity badges
- Copy to clipboard button
- Export options

---

## 🎯 Success Metrics

- [ ] All CLI functionality accessible via UI
- [ ] File upload success rate > 99%
- [ ] Page load time < 2 seconds
- [ ] API response time < 5 seconds (small files)
- [ ] Mobile responsive (works on tablets/phones)
- [ ] Accessibility (WCAG 2.1 AA)
- [ ] Error recovery (user-friendly error messages)
- [ ] Browser support (Chrome, Firefox, Safari, Edge)

---

## 📚 Key Decisions Summary

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Framework** | React 18 + TypeScript | Industry standard, type safety |
| **Build Tool** | Vite | Fast, modern, great DX |
| **UI Library** | Material-UI | Comprehensive, accessible, well-documented |
| **State** | Zustand | Simple, lightweight vs Redux |
| **Routing** | React Router v6 | Standard, powerful |
| **Data Fetching** | React Query | Caching, automatic refetching |
| **File Upload** | react-dropzone | Best UX for drag & drop |

---

## 🔄 Next Steps

1. ✅ Architecture designed (this document)
2. ⏳ Setup React project (Task 4)
3. ⏳ Create FastAPI endpoints (Task 2)
4. ⏳ Integrate CLI scripts (Task 3)
5. ⏳ Build UI components (Tasks 5-8)
6. ⏳ Create navigation (Task 9)
7. ⏳ Add job tracking (Task 10)
8. ⏳ Documentation (Task 11)

---

**Document Version:** 1.0  
**Last Updated:** 2026-07-29  
**Status:** ✅ Architecture Design Complete  
**Next:** Setup React Project
