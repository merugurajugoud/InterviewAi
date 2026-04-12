import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getResult, downloadReport } from '../services/api'
import toast from 'react-hot-toast'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from 'recharts'
import { Download, ArrowLeft, ShieldCheck, AlertCircle, TrendingUp } from 'lucide-react'

export default function ResultPage() {
  const { resultId } = useParams()
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [formatModal, setFormatModal] = useState(false)

  useEffect(() => {
    getResult(resultId)
      .then((res) => setData(res.data))
      .catch(() => toast.error('Failed to load result'))
      .finally(() => setLoading(false))
  }, [resultId])

  if (loading) return <div className="flex items-center justify-center h-screen text-gray-400">Loading result…</div>
  if (!data) return null

  const { result, feedback, candidate } = data
  const strengthColor = {
    'Strong': '#22c55e',
    'Moderate': '#6366f1',
    'Developing': '#f59e0b',
    'Needs Improvement': '#ef4444',
  }[result?.decision] || '#6366f1'

  const featureData = Object.entries(result?.feature_breakdown || {}).map(([name, value]) => ({
    name: name.length > 22 ? name.slice(0, 20) + '…' : name,
    value: parseFloat((value * 100).toFixed(1)),
  }))

  // Bias flags
  const biasFlags = result?.bias_flags || {}
  const biasWarnings = Object.entries(biasFlags).filter(
    ([k, v]) => typeof v === 'string'
  )

  return (
    <div className="min-h-screen bg-gray-950 p-6 animate-fade-in">
      <div className="max-w-3xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <button onClick={() => navigate(-1)} className="flex items-center gap-2 text-gray-400 hover:text-white text-sm">
            <ArrowLeft size={16} /> Back
          </button>
          <button
            onClick={() => setFormatModal(true)}
            className="btn-primary flex items-center gap-2"
          >
            <Download size={16} /> Download Report
          </button>
        </div>

        {/* Candidate + Decision Header */}
        <div className="card mb-6">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div>
              <h1 className="text-2xl font-bold text-white">{candidate?.name || 'Candidate'}</h1>
              <p className="text-gray-400 text-sm">{candidate?.email} · {candidate?.job_role}</p>
            </div>
            <div className="flex flex-col items-start md:items-end gap-2">
              <span className="px-4 py-2 rounded-full text-base font-semibold text-white" style={{ background: strengthColor }}>
                <TrendingUp size={16} className="inline mr-1" />
                {result?.decision}
              </span>
              <p className="text-3xl font-extrabold text-white">{result?.score}
                <span className="text-lg text-gray-400 font-normal"> / 100</span>
              </p>
              <p className="text-sm text-gray-400">Confidence: <span className="text-brand-400 font-semibold">{result?.confidence}%</span></p>
            </div>
          </div>
        </div>

        {/* Feature Breakdown Chart */}
        {featureData.length > 0 && (
          <div className="card mb-6">
            <h2 className="font-semibold text-white mb-4">Feature Score Breakdown</h2>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={featureData} layout="vertical" margin={{ left: 20 }}>
                <XAxis type="number" domain={[0, 100]} tick={{ fill: '#9ca3af', fontSize: 11 }} unit="%" />
                <YAxis type="category" dataKey="name" tick={{ fill: '#d1d5db', fontSize: 11 }} width={160} />
                <Tooltip
                  contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8 }}
                  formatter={(v) => [`${v}%`]}
                />
                <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                  {featureData.map((entry, idx) => (
                    <Cell key={idx} fill={entry.value >= 50 ? '#22c55e' : entry.value >= 30 ? '#f59e0b' : '#ef4444'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Explanations */}
        {result?.explanations?.length > 0 && (
          <div className="card mb-6">
            <h2 className="font-semibold text-white mb-4">Analysis Summary</h2>
            <ul className="space-y-3">
              {result.explanations.map((r, i) => (
                <li key={i} className="flex items-start gap-3 text-sm text-gray-300 p-3 bg-gray-800/50 rounded-xl">
                  <span className="w-6 h-6 rounded-full bg-brand-600/30 text-brand-400 flex items-center justify-center flex-shrink-0 text-xs font-bold">{i + 1}</span>
                  {r}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Structured Feedback */}
        {feedback && (
          <div className="card mb-6">
            <h2 className="font-semibold text-white mb-4">Actionable Feedback</h2>
            {[
              { label: '🔧 Skill Gaps', items: feedback.skill_gaps, color: 'text-red-400' },
              { label: '💬 Communication Gaps', items: feedback.communication_gaps, color: 'text-yellow-400' },
              { label: '📅 Experience Gaps', items: feedback.experience_gaps, color: 'text-orange-400' },
              { label: '✅ Improvement Tips', items: feedback.improvement_suggestions, color: 'text-green-400' },
            ].map(({ label, items, color }) =>
              items?.length ? (
                <div key={label} className="mb-5">
                  <h3 className={`text-sm font-semibold mb-2 ${color}`}>{label}</h3>
                  <ul className="space-y-1">
                    {items.map((item, i) => (
                      <li key={i} className="flex items-start gap-2 text-sm text-gray-300">
                        <span className="text-gray-600 mt-0.5">—</span> {item}
                      </li>
                    ))}
                  </ul>
                </div>
              ) : null
            )}
          </div>
        )}

        {/* Bias Flags */}
        <div className="card">
          <h2 className="font-semibold text-white mb-4 flex items-center gap-2">
            <ShieldCheck size={18} className="text-green-400" /> Fairness & Bias Report
          </h2>
          <div className="flex flex-wrap gap-2 mb-3">
            <span className="badge-selected text-xs">✓ Gender pronouns scrubbed</span>
            <span className="badge-selected text-xs">✓ Names anonymized during analysis</span>
          </div>
          {biasWarnings.length > 0 ? (
            <div className="space-y-2">
              {biasWarnings.map(([k, v]) => (
                <div key={k} className="flex items-start gap-2 text-sm text-yellow-300 bg-yellow-900/20 border border-yellow-800 rounded-xl p-3">
                  <AlertCircle size={15} className="flex-shrink-0 mt-0.5" /> {v}
                </div>
              ))}
            </div>
          ) : (
            <p className="text-green-400 text-sm">No bias flags detected. Evaluation appears fair.</p>
          )}
        </div>
      </div>
      {formatModal && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={() => setFormatModal(false)}>
          <div className="bg-gray-900 border border-gray-700 rounded-xl p-6 flex flex-col gap-4 min-w-[240px]" onClick={e => e.stopPropagation()}>
            <p className="text-white font-semibold text-center">Select Report Format</p>
            <button onClick={() => { downloadReport(resultId, 'pdf').catch(() => toast.error('Download failed')); setFormatModal(false) }}
              className="btn-primary flex items-center justify-center gap-2">
              <Download size={14} /> PDF
            </button>
            <button onClick={() => { downloadReport(resultId, 'docx').catch(() => toast.error('Download failed')); setFormatModal(false) }}
              className="btn-secondary flex items-center justify-center gap-2">
              <Download size={14} /> DOCX
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
