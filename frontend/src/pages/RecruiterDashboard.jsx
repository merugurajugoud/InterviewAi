import { useEffect, useState, useCallback } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth.jsx'
import { getRecruiterDashboard, downloadReport } from '../services/api'
import toast from 'react-hot-toast'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts'
import { LogOut, Upload, Search, Download, Eye, Bot } from 'lucide-react'

const COLORS = ['#6366f1', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6']

export default function RecruiterDashboard() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [data, setData] = useState(null)
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')
  const [loading, setLoading] = useState(true)
  const [formatModal, setFormatModal] = useState({ open: false, resultId: null })

  const fetchData = useCallback(() => {
    setLoading(true)
    getRecruiterDashboard()
      .then((res) => setData(res.data))
      .catch(() => toast.error('Failed to load dashboard'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => { fetchData() }, [location.key, fetchData])

  const handleLogout = () => { logout(); navigate('/') }

  const candidates = data?.candidates || []
  const analytics = data?.analytics || {}

  const filtered = candidates.filter((c) => {
    const matchSearch = c.name?.toLowerCase().includes(search.toLowerCase()) ||
      c.email?.toLowerCase().includes(search.toLowerCase())
    const matchFilter = filter === 'All' || c.decision === filter
    return matchSearch && matchFilter
  })

  const pieData = Object.entries(analytics.decision_counts || {}).map(([name, value]) => ({ name, value }))
  const barData = analytics.score_distribution
    ? analytics.score_distribution.labels.map((l, i) => ({
        range: l, count: analytics.score_distribution.values[i],
      }))
    : []

  if (loading) return <div className="flex items-center justify-center h-screen text-gray-400">Loading dashboard…</div>

  return (
    <div className="min-h-screen bg-gray-950 p-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-white">Recruiter Dashboard</h1>
          <p className="text-gray-400 text-sm">Welcome, {user?.username}</p>
        </div>
        <div className="flex gap-3">
          <button onClick={() => navigate('/upload')} className="btn-primary flex items-center gap-2">
            <Upload size={16} /> Upload
          </button>
          <button onClick={() => navigate('/assistant')} className="btn-secondary flex items-center gap-2 border border-brand-500/30 text-brand-400 hover:bg-brand-500/20">
            <Bot size={16} /> Chat AI
          </button>
          <button onClick={handleLogout} className="btn-secondary flex items-center gap-2">
            <LogOut size={16} /> Logout
          </button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Total Candidates', value: analytics.total_candidates || 0 },
          { label: 'Average Score', value: `${analytics.avg_score || 0}%` },
          { label: 'Strong Profiles', value: analytics.decision_counts?.Strong || 0 },
          { label: 'Need Improvement', value: analytics.decision_counts?.['Needs Improvement'] || 0 },
        ].map(({ label, value }) => (
          <div key={label} className="card text-center">
            <p className="text-3xl font-bold text-brand-400">{value}</p>
            <p className="text-gray-400 text-sm mt-1">{label}</p>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        <div className="card">
          <h3 className="font-semibold text-white mb-4">Score Distribution</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={barData}>
              <XAxis dataKey="range" tick={{ fill: '#9ca3af', fontSize: 12 }} />
              <YAxis tick={{ fill: '#9ca3af', fontSize: 12 }} />
              <Tooltip contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8 }} />
              <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="card">
          <h3 className="font-semibold text-white mb-4">Decision Breakdown</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="45%" outerRadius={70}>
                {pieData.map((_, idx) => <Cell key={idx} fill={COLORS[idx % COLORS.length]} />)}
              </Pie>
              <Legend wrapperStyle={{ color: '#9ca3af', fontSize: 11 }} />
              <Tooltip contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8 }} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Candidate Table */}
      <div className="card">
        <div className="flex flex-col md:flex-row gap-3 mb-4">
          <div className="relative flex-1">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
            <input
              className="input pl-9"
              placeholder="Search by name or email…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <select className="input md:w-40" value={filter} onChange={(e) => setFilter(e.target.value)}>
            {['All', 'Strong', 'Moderate', 'Developing', 'Needs Improvement', 'Pending'].map((f) => (
              <option key={f}>{f}</option>
            ))}
          </select>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-800 text-gray-400">
                <th className="text-left py-3 px-2">Name</th>
                <th className="text-left py-3 px-2">Email</th>
                <th className="text-left py-3 px-2">Role</th>
                <th className="text-left py-3 px-2">Score</th>
                <th className="text-left py-3 px-2">Strength</th>
                <th className="text-left py-3 px-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {filtered.length === 0 ? (
                <tr><td colSpan={6} className="text-center text-gray-500 py-8">No candidates found</td></tr>
              ) : filtered.map((c) => (
                <tr key={c.id} className="border-b border-gray-800/50 hover:bg-gray-800/30 transition">
                  <td className="py-3 px-2 font-medium text-white">{c.name}</td>
                  <td className="py-3 px-2 text-gray-400">{c.email}</td>
                  <td className="py-3 px-2 text-gray-400">{c.job_role || '—'}</td>
                  <td className="py-3 px-2 text-brand-400 font-semibold">
                    {c.score != null ? `${c.score}%` : '—'}
                  </td>
                  <td className="py-3 px-2">
                    <span className="px-2 py-1 rounded-full text-xs font-semibold text-white" style={{
                      background: {
                        'Strong': '#22c55e', 'Moderate': '#6366f1',
                        'Developing': '#f59e0b', 'Needs Improvement': '#ef4444',
                      }[c.decision] || '#6b7280'
                    }}>{c.decision || 'Pending'}</span>
                  </td>
                  <td className="py-3 px-2">
                    <div className="flex gap-2">
                      {c.result_id && (
                        <>
                          <button
                            onClick={() => navigate(`/result/${c.result_id}`)}
                            className="p-1.5 rounded-lg bg-brand-600/20 hover:bg-brand-600/40 text-brand-400 transition"
                            title="View result"
                          >
                            <Eye size={14} />
                          </button>
                          <button
                            onClick={() => setFormatModal({ open: true, resultId: c.result_id })}
                            className="p-1.5 rounded-lg bg-green-600/20 hover:bg-green-600/40 text-green-400 transition"
                            title="Download Report"
                          >
                            <Download size={14} />
                          </button>
                        </>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      {formatModal.open && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={() => setFormatModal({ open: false, resultId: null })}>
          <div className="bg-gray-900 border border-gray-700 rounded-xl p-6 flex flex-col gap-4 min-w-[240px]" onClick={e => e.stopPropagation()}>
            <p className="text-white font-semibold text-center">Select Report Format</p>
            <button
              onClick={() => { downloadReport(formatModal.resultId, 'pdf').catch(() => toast.error('Download failed')); setFormatModal({ open: false, resultId: null }) }}
              className="btn-primary flex items-center justify-center gap-2"
            >
              <Download size={14} /> PDF
            </button>
            <button
              onClick={() => { downloadReport(formatModal.resultId, 'docx').catch(() => toast.error('Download failed')); setFormatModal({ open: false, resultId: null }) }}
              className="btn-secondary flex items-center justify-center gap-2"
            >
              <Download size={14} /> DOCX
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
