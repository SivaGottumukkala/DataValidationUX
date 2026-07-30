/**
 * API Client - Axios configuration and HTTP client setup
 */

import axios from 'axios'

// Detect if we should use proxy or direct connection
const isDevelopment = import.meta.env.DEV
const useDirectConnection = localStorage.getItem('useDirectConnection') === 'true'

const apiClient = axios.create({
  baseURL: useDirectConnection ? 'http://localhost:8000/api' : '/api',
  timeout: 300000, // 5 minutes for large file uploads
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: false,
})

// Log connection mode
if (isDevelopment) {
  console.log('🔌 API Client Mode:', useDirectConnection ? 'Direct (localhost:8000)' : 'Proxy (/api)')
  console.log('💡 To switch: localStorage.setItem("useDirectConnection", "true") and refresh')
}

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Can add auth tokens here in the future
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    // Handle errors globally
    if (error.response) {
      // Server responded with error status
      console.error('API Error:', error.response.data)
    } else if (error.request) {
      // Request made but no response
      console.error('Network Error:', error.message)
    } else {
      console.error('Error:', error.message)
    }
    return Promise.reject(error)
  }
)

export default apiClient
