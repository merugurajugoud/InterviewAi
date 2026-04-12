import { useEffect, useState, useCallback } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth.jsx'
import { getCandidateDashboard, downloadReport } from '../services/api'
import toast from 'react-hot-toast'
import { LogOut, Download, TrendingUp, AlertCircle, Bot, Plus } from 'lucide-react'
import { RadialBarChart, RadialBar, ResponsiveContainer } from 'recharts'

export default function CandidateDashboard() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [formatModal, setFormatModal] = useState({ open: false, resultId: null })

  const fetchData = useCallback(() => {
    const email = localStorage.getItem('email')
    if (!email) { setLoading(false); return }
    setLoading(true)
    getCandidateDashboard(email)
      .then((res) => setData(res.data))
      .catch(() => toast.error('Failed to load your data'))
      .finally(() => setLoading(false))
  }, [])

  // Refetch every time this page is navigated to
  useEffect(() => { fetchData() }, [location.key, fetchData])

  const handleLogout = () => { logout(); navigate('/') }

  const result = data?.result
  const feedback = data?.feedback
  const candidate = data?.candidate
  const strengthColor = {
    'Strong': '#22c55e', 'Moderate': '#6366f1',
    'Developing': '#f59e0b', 'Needs Improvement': '#ef4444',
  }[result?.decision] || '#6366f1'

  if (loading) return <div className="flex items-center justify-center h-screen text-gray-400">Loading…</div>

  return (
    <div className="min-h-screen bg-gray-950 p-6 animate-fade-in">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-white">My Evaluation</h1>
            <p className="text-gray-400 text-sm">Welcome, {user?.username}</p>
          </div>
          <div className="flex items-center gap-3">
            <button onClick={() => navigate('/assistant')} className="btn-primary flex items-center gap-2">
              <Bot size={16} /> Chat AI
            </button>
            <button onClick={handleLogout} className="btn-secondary flex items-center gap-2">
              <LogOut size={16} /> Logout
            </button>
          </div>
        </div>
        
        {/* Floating Self Eval CTA */}
        {result && (
          <div className="mb-6 flex justify-end">
            <button onClick={() => navigate('/self-evaluate')} className="btn-secondary flex items-center gap-2 border border-brand-500/30 text-brand-400 hover:bg-brand-500/20">
              <Plus size={16} /> New Self-Evaluation
            </button>
          </div>
        )}

        {!result ? (
          <div className="card text-center py-16">
            <AlertCircle size={40} className="text-gray-600 mx-auto mb-4" />
            <h2 className="text-lg font-semibold text-white mb-2">No Evaluation Found</h2>
            <p className="text-gray-400 max-w-sm mx-auto mb-6">You can wait for a recruiter to evaluate your interview, or you can run a self-analysis mock interview right now.</p>
            <button onClick={() => navigate('/self-evaluate')} className="btn-primary px-8 flex items-center gap-2 mx-auto">
              <Plus size={18} /> Start Self-Analysis
            </button>
          </div>
        ) : (
          <>
            {/* Score + Decision */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              <div className="card flex flex-col items-center">
                <p className="text-gray-400 text-sm mb-2">Your Score</p>
                <div className="relative w-40 h-40">
                  <ResponsiveContainer width="100%" height="100%">
                    <RadialBarChart
                      cx="50%" cy="50%"
                      innerRadius="65%" outerRadius="100%"
                      startAngle={90} endAngle={90 - 360 * (result.score / 100)}
                      data={[{ value: result.score, fill: strengthColor }]}
                    >
                      <RadialBar dataKey="value" cornerRadius={8} />
                    </RadialBarChart>
                  </ResponsiveContainer>
                  <p className="absolute inset-0 flex items-center justify-center text-4xl font-extrabold text-white">{result.score}%</p>
                </div>
              </div>

              <div className="card flex flex-col justify-center gap-4">
                <div>
                  <p className="text-gray-400 text-sm mb-1">Strength Level</p>
                  <span className="px-4 py-1.5 rounded-full text-base font-semibold text-white" style={{ background: strengthColor }}>
                    <TrendingUp size={16} className="inline mr-1" />
                    {result.decision}
                  </span>
                </div>
                <div>
                  <p className="text-gray-400 text-sm mb-1">Confidence</p>
                  <div className="w-full bg-gray-800 rounded-full h-3">
                    <div
                      className="h-3 rounded-full bg-brand-500 transition-all"
                      style={{ width: `${result.confidence}%` }}
                    />
                  </div>
                  <p className="text-brand-400 font-semibold text-sm mt-1">{result.confidence}%</p>
                </div>
                {result.result_id || result.id ? (
                  <button
                    onClick={() => setFormatModal({ open: true, resultId: result.id || result.result_id })}
                    className="btn-secondary flex items-center gap-2 w-fit"
                  >
                    <Download size={14} /> Download Report
                  </button>
                ) : null}
              </div>
            </div>

            {/* Explanation */}
            {result.explanations?.length > 0 && (
              <div className="card mb-6">
                <h2 className="font-semibold text-white mb-4">Analysis Summary</h2>
                <ul className="space-y-2">
                  {result.explanations.map((r, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-300">
                      <span className="w-5 h-5 rounded-full bg-brand-600/20 text-brand-400 flex items-center justify-center flex-shrink-0 text-xs font-bold">{i + 1}</span>
                      {r}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Feedback */}
            {feedback && (
              <div className="card">
                <h2 className="font-semibold text-white mb-4 flex items-center gap-2">
                  <TrendingUp size={18} className="text-brand-400" /> Improvement Suggestions
                </h2>
                {[
                  { title: 'Skill Gaps', items: feedback.skill_gaps, color: 'red' },
                  { title: 'Communication Gaps', items: feedback.communication_gaps, color: 'yellow' },
                  { title: 'Experience Gaps', items: feedback.experience_gaps, color: 'orange' },
                  { title: 'Actionable Tips', items: feedback.improvement_suggestions, color: 'brand' },
                ].map(({ title, items, color }) =>
                  items?.length > 0 ? (
                    <div key={title} className="mb-4">
                      <h3 className={`text-sm font-semibold text-${color === 'brand' ? 'brand' : color}-400 mb-2`}>{title}</h3>
                      <ul className="space-y-1">
                        {items.map((item, i) => (
                          <li key={i} className="flex items-start gap-2 text-sm text-gray-300">
                            <span className="text-gray-500 mt-0.5">•</span> {item}
                          </li>
                        ))}
                      </ul>
                    </div>
                  ) : null
                )}
              </div>
            )}
          </>
        )}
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
