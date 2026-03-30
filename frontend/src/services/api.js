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
export const getReportUrl = (resultId) => `/api/predict/report/${resultId}`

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
