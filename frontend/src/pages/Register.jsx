import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { registerUser } from '../services/api'
import toast from 'react-hot-toast'
import { Brain } from 'lucide-react'

export default function Register() {
  const [params] = useSearchParams()
  const role = params.get('role') || 'candidate'
  const [form, setForm] = useState({ username: '', email: '', password: '', role })
  const [errors, setErrors] = useState({})
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const validateForm = () => {
    const newErrors = {}
    if (form.username.length < 3) newErrors.username = 'Username must be at least 3 characters'
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) newErrors.email = 'Invalid email format'
    if (form.password.length < 6) newErrors.password = 'Password must be at least 6 characters'
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!validateForm()) {
      toast.error('Please fix the errors in the form')
      return
    }
    setLoading(true)
    try {
      await registerUser(form)
      toast.success('Account created! Please log in.')
      navigate(`/login?role=${role}`)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Registration failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gray-950">
      <div className="w-full max-w-md animate-fade-in">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-brand-600/20 mb-4">
            <Brain size={28} className="text-brand-400" />
          </div>
          <h1 className="text-2xl font-bold text-white">Create Account</h1>
          <p className="text-gray-400 text-sm mt-1">
            Register as {role === 'admin' ? 'Recruiter (Admin)' : 'Candidate'}
          </p>
        </div>

        <div className="card">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="label">Username</label>
              <input
                id="username"
                className={`input ${errors.username ? 'border-red-500/50 focus:border-red-500 focus:ring-red-500/20' : ''}`}
                placeholder="johndoe"
                value={form.username}
                onChange={(e) => {
                  setForm({ ...form, username: e.target.value })
                  if (errors.username) setErrors({ ...errors, username: null })
                }}
                required
              />
              {errors.username && <p className="text-red-400 text-xs mt-1.5">{errors.username}</p>}
            </div>
            <div>
              <label className="label">Email</label>
              <input
                id="reg-email"
                type="email"
                className={`input ${errors.email ? 'border-red-500/50 focus:border-red-500 focus:ring-red-500/20' : ''}`}
                placeholder="you@example.com"
                value={form.email}
                onChange={(e) => {
                  setForm({ ...form, email: e.target.value })
                  if (errors.email) setErrors({ ...errors, email: null })
                }}
                required
              />
              {errors.email && <p className="text-red-400 text-xs mt-1.5">{errors.email}</p>}
            </div>
            <div>
              <label className="label">Role</label>
              <select
                id="role"
                className="input"
                value={form.role}
                onChange={(e) => setForm({ ...form, role: e.target.value })}
              >
                <option value="candidate">Candidate</option>
                <option value="admin">Recruiter (Admin)</option>
              </select>
            </div>
            <div>
              <label className="label">Password</label>
              <input
                id="reg-password"
                type="password"
                className={`input ${errors.password ? 'border-red-500/50 focus:border-red-500 focus:ring-red-500/20' : ''}`}
                placeholder="Min 6 characters"
                value={form.password}
                onChange={(e) => {
                  setForm({ ...form, password: e.target.value })
                  if (errors.password) setErrors({ ...errors, password: null })
                }}
                required
              />
              {errors.password && <p className="text-red-400 text-xs mt-1.5">{errors.password}</p>}
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full mt-2">
              {loading ? 'Creating account…' : 'Register'}
            </button>
          </form>
          <p className="text-center text-sm text-gray-400 mt-4">
            Already have an account?{' '}
            <Link to={`/login?role=${role}`} className="text-brand-400 hover:underline">Sign in</Link>
          </p>
        </div>
        <p className="text-center mt-4">
          <Link to="/" className="text-sm text-gray-500 hover:text-gray-300">← Back to home</Link>
        </p>
      </div>
    </div>
  )
}
