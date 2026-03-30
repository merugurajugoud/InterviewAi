import { useState, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { selfEvaluate } from '../services/api'
import toast from 'react-hot-toast'
import { Upload, FileText, Loader, Sparkles, ArrowLeft, Mic, FileAudio } from 'lucide-react'

export default function SelfEvaluatePage() {
  const navigate = useNavigate()
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState('')
  const fileRef = useRef()

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!file) { toast.error('Please select a file first'); return }
    setLoading(true)
    setProgress('Uploading your transcript…')

    try {
      const fd = new FormData()
      fd.append('file', file)

      setProgress('Analyzing with NLP & ML pipeline…')
      const res = await selfEvaluate(fd)

      toast.success('Self-evaluation complete!')
      navigate(`/result/${res.data.result_id}`)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Self-evaluation failed')
    } finally {
      setLoading(false)
      setProgress('')
    }
  }

  const isAudio = file && /\.(mp3|wav|m4a)$/i.test(file.name)

  return (
    <div className="min-h-screen bg-gray-950 p-6 animate-fade-in">
      <div className="max-w-2xl mx-auto">
        <button onClick={() => navigate('/candidate')} className="text-gray-500 hover:text-gray-300 text-sm mb-6 flex items-center gap-1">
          <ArrowLeft size={14} /> Back to Dashboard
        </button>

        <div className="text-center mb-10">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-brand-600/20 mb-4">
            <Sparkles size={32} className="text-brand-400" />
          </div>
          <h1 className="text-2xl font-bold text-white mb-2">Self-Analysis</h1>
          <p className="text-gray-400 text-sm max-w-md mx-auto">
            Upload a mock interview transcript or audio recording. Our AI will analyze your performance, identify competency gaps, and provide actionable improvement tips — all in one step.
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="card mb-6">
            <h2 className="font-semibold text-white mb-4 flex items-center gap-2">
              <FileText size={18} /> Upload Your Interview
            </h2>

            <div
              className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all ${
                file ? 'border-brand-500 bg-brand-500/5' : 'border-gray-700 hover:border-brand-500'
              }`}
              onClick={() => fileRef.current.click()}
            >
              {file ? (
                <div className="flex flex-col items-center gap-3">
                  {isAudio ? (
                    <FileAudio size={40} className="text-brand-400" />
                  ) : (
                    <FileText size={40} className="text-brand-400" />
                  )}
                  <p className="text-green-400 font-medium">{file.name}</p>
                  <p className="text-gray-500 text-xs">Click to change file</p>
                </div>
              ) : (
                <>
                  <Upload size={40} className="text-gray-600 mx-auto mb-3" />
                  <p className="text-gray-300 font-medium">Click or drag to upload</p>
                  <div className="flex items-center justify-center gap-4 mt-3">
                    <span className="flex items-center gap-1 text-xs text-gray-500">
                      <FileText size={12} /> PDF / TXT
                    </span>
                    <span className="text-gray-700">|</span>
                    <span className="flex items-center gap-1 text-xs text-gray-500">
                      <Mic size={12} /> MP3 / WAV / M4A
                    </span>
                  </div>
                  <p className="text-gray-600 text-xs mt-2">Max 10MB</p>
                </>
              )}
              <input
                ref={fileRef}
                type="file"
                accept=".pdf,.txt,.text,.wav,.mp3,.m4a"
                className="hidden"
                onChange={(e) => setFile(e.target.files[0])}
              />
            </div>
          </div>

          {/* Analysis Info */}
          <div className="card mb-6 bg-gray-900/50 border border-gray-800">
            <h3 className="text-sm font-semibold text-white mb-3">What you'll receive:</h3>
            <div className="grid grid-cols-2 gap-3">
              {[
                { icon: '📊', label: 'Overall Score', desc: 'ML-powered competency rating' },
                { icon: '🔍', label: 'Gap Analysis', desc: 'Skills, communication & experience gaps' },
                { icon: '🧠', label: 'AI Explanations', desc: 'SHAP-powered reasoning for your score' },
                { icon: '📋', label: 'Downloadable Report', desc: 'PDF export of your full analysis' },
              ].map(({ icon, label, desc }) => (
                <div key={label} className="flex items-start gap-2 p-3 rounded-lg bg-gray-800/50">
                  <span className="text-lg">{icon}</span>
                  <div>
                    <p className="text-xs font-semibold text-white">{label}</p>
                    <p className="text-xs text-gray-500">{desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button
            type="submit"
            disabled={loading || !file}
            className="btn-primary w-full flex items-center justify-center gap-2 py-3 text-base"
          >
            {loading ? (
              <>
                <Loader size={18} className="animate-spin" />
                <span>{progress}</span>
              </>
            ) : (
              <>
                <Sparkles size={18} />
                Run Self-Analysis
              </>
            )}
          </button>
        </form>
      </div>
    </div>
  )
}
