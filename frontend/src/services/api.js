import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Handle 401 globally
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.clear()
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

// ── Auth ──────────────────────────────────────────────────────────────────────
export const registerUser = (data) => api.post('/auth/register', data)
export const loginUser = (data) => api.post('/auth/login', data)
export const getMe = () => api.get('/auth/me')

// ── Upload ────────────────────────────────────────────────────────────────────
export const uploadProfile = (formData) =>
  api.post('/upload/profile', formData, { headers: { 'Content-Type': 'multipart/form-data' } })

export const uploadTranscript = (candidateId, formData) =>
  api.post(`/upload/transcript/${candidateId}`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })

// ── Process & Predict ─────────────────────────────────────────────────────────
export const processInterview = (interviewId) => api.post(`/process/${interviewId}`)
export const runPrediction = (interviewId) => api.post(`/predict/${interviewId}`)
export const getReportUrl = (resultId, format = 'pdf') => `/api/predict/report/${resultId}?format=${format}`

export const downloadReport = async (resultId, format = 'pdf') => {
  const res = await api.get(`/predict/report/${resultId}?format=${format}`, { responseType: 'blob' })
  // Check if server returned an error (blob will be JSON)
  const contentType = res.headers['content-type'] || ''
  if (contentType.includes('application/json')) {
    const text = await res.data.text()
    try {
      const json = JSON.parse(text)
      throw new Error(json.detail || 'Download failed')
    } catch {
      throw new Error('Download failed')
    }
  }
  const mime = format === 'docx'
    ? 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    : 'application/pdf'
  const blob = new Blob([res.data], { type: mime })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `report.${format}`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

// ── Dashboard ─────────────────────────────────────────────────────────────────
export const getRecruiterDashboard = () => api.get('/dashboard/recruiter')
export const getCandidateDashboard = (email) => api.get(`/dashboard/candidate/${email}`)
export const getResult = (resultId) => api.get(`/dashboard/result/${resultId}`)

// ── Assistant ─────────────────────────────────────────────────────────────────
export const askAssistant = (data) => api.post('/assistant/chat', data)

// ── Candidate Self-Evaluation ─────────────────────────────────────────────────
export const selfEvaluate = (formData) =>
  api.post('/candidate/self_evaluate', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })

export default api
