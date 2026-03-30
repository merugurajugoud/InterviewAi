import { useState, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { uploadProfile, uploadTranscript, processInterview, runPrediction } from '../services/api'
import toast from 'react-hot-toast'
import { Upload, FileText, User, ChevronRight, CheckCircle, Loader } from 'lucide-react'

const STEPS = ['Profile', 'Transcript', 'Analyze']

export default function UploadPage() {
  const navigate = useNavigate()
  const [step, setStep] = useState(0)
  const [loading, setLoading] = useState(false)
  const [candidateId, setCandidateId] = useState(null)
  const [interviewId, setInterviewId] = useState(null)
  const [file, setFile] = useState(null)
  const fileRef = useRef()

  const [profile, setProfile] = useState({
    name: '', email: '', skills: '', experience_years: 0, education: '', job_role: '',
  })

  const handleProfileSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const fd = new FormData()
      Object.entries(profile).forEach(([k, v]) => fd.append(k, v))
      const res = await uploadProfile(fd)
      setCandidateId(res.data.candidate_id)
      toast.success('Profile saved!')
      setStep(1)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to save profile')
    } finally { setLoading(false) }
  }

  const handleTranscriptSubmit = async (e) => {
    e.preventDefault()
    if (!file) { toast.error('Please select a file'); return }
    setLoading(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const res = await uploadTranscript(candidateId, fd)
      setInterviewId(res.data.interview_id)
      toast.success('Transcript uploaded!')
      setStep(2)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Upload failed')
    } finally { setLoading(false) }
  }

  const handleAnalyze = async () => {
    setLoading(true)
    try {
      toast.loading('Running NLP analysis…', { id: 'nlp' })
      await processInterview(interviewId)
      toast.loading('Running ML prediction…', { id: 'nlp' })
      const res = await runPrediction(interviewId)
      toast.success('Analysis complete!', { id: 'nlp' })
      navigate(`/result/${res.data.result_id}`)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Analysis failed', { id: 'nlp' })
    } finally { setLoading(false) }
  }

  return (
    <div className="min-h-screen bg-gray-950 p-6 animate-fade-in">
      <div className="max-w-2xl mx-auto">
        <button onClick={() => navigate('/recruiter')} className="text-gray-500 hover:text-gray-300 text-sm mb-6 block">
          ← Back to Dashboard
        </button>
        <h1 className="text-2xl font-bold text-white mb-8">New Candidate Evaluation</h1>

        {/* Stepper */}
        <div className="flex items-center mb-10">
          {STEPS.map((s, i) => (
            <div key={s} className="flex items-center">
              <div className={`flex items-center justify-center w-9 h-9 rounded-full font-semibold text-sm transition
                ${i < step ? 'bg-green-600 text-white' : i === step ? 'bg-brand-600 text-white' : 'bg-gray-800 text-gray-500'}`}>
                {i < step ? <CheckCircle size={16} /> : i + 1}
              </div>
              <span className={`ml-2 text-sm font-medium ${i === step ? 'text-white' : 'text-gray-500'}`}>{s}</span>
              {i < STEPS.length - 1 && <ChevronRight size={16} className="text-gray-700 mx-3" />}
            </div>
          ))}
        </div>

        {/* Step 0: Profile */}
        {step === 0 && (
          <div className="card">
            <h2 className="font-semibold text-white mb-6 flex items-center gap-2"><User size={18} /> Candidate Profile</h2>
            <form onSubmit={handleProfileSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Full Name *</label>
                  <input id="cand-name" className="input" placeholder="John Doe" required
                    value={profile.name} onChange={(e) => setProfile({ ...profile, name: e.target.value })} />
                </div>
                <div>
                  <label className="label">Email *</label>
                  <input id="cand-email" type="email" className="input" placeholder="john@example.com" required
                    value={profile.email} onChange={(e) => setProfile({ ...profile, email: e.target.value })} />
                </div>
              </div>
              <div>
                <label className="label">Job Role</label>
                <input id="job-role" className="input" placeholder="e.g. Software Engineer"
                  value={profile.job_role} onChange={(e) => setProfile({ ...profile, job_role: e.target.value })} />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Experience (years)</label>
                  <input id="exp-years" type="number" min="0" max="50" step="0.5" className="input"
                    value={profile.experience_years}
                    onChange={(e) => setProfile({ ...profile, experience_years: parseFloat(e.target.value) })} />
                </div>
                <div>
                  <label className="label">Education</label>
                  <select id="education" className="input"
                    value={profile.education} onChange={(e) => setProfile({ ...profile, education: e.target.value })}>
                    <option value="">Select…</option>
                    <option>Diploma</option>
                    <option>Bachelor's</option>
                    <option>Master's</option>
                    <option>PhD</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="label">Skills (comma-separated)</label>
                <input id="skills" className="input" placeholder="Python, React, SQL, Docker…"
                  value={profile.skills} onChange={(e) => setProfile({ ...profile, skills: e.target.value })} />
              </div>
              <button type="submit" disabled={loading} className="btn-primary w-full mt-2">
                {loading ? 'Saving…' : 'Save Profile & Continue →'}
              </button>
            </form>
          </div>
        )}

        {/* Step 1: Transcript */}
        {step === 1 && (
          <div className="card">
            <h2 className="font-semibold text-white mb-6 flex items-center gap-2"><FileText size={18} /> Upload Transcript</h2>
            <form onSubmit={handleTranscriptSubmit} className="space-y-6">
              <div
                className="border-2 border-dashed border-gray-700 rounded-xl p-10 text-center cursor-pointer hover:border-brand-500 transition"
                onClick={() => fileRef.current.click()}
              >
                <Upload size={36} className="text-gray-600 mx-auto mb-3" />
                {file ? (
                  <p className="text-green-400 font-medium">{file.name}</p>
                ) : (
                  <>
                    <p className="text-gray-300 font-medium">Click or drag to upload</p>
                    <p className="text-gray-500 text-sm mt-1">PDF, TXT, or Audio (MP3/WAV) — Max 10MB</p>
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
              <button type="submit" disabled={loading || !file} className="btn-primary w-full">
                {loading ? 'Uploading…' : 'Upload & Continue →'}
              </button>
            </form>
          </div>
        )}

        {/* Step 2: Analyze */}
        {step === 2 && (
          <div className="card text-center py-10">
            <div className="w-16 h-16 rounded-2xl bg-brand-600/20 flex items-center justify-center mx-auto mb-4">
              {loading ? <Loader size={32} className="text-brand-400 animate-spin" /> : <CheckCircle size={32} className="text-green-400" />}
            </div>
            <h2 className="font-bold text-white text-xl mb-2">Ready to Analyze</h2>
            <p className="text-gray-400 text-sm mb-8">
              This will run NLP extraction → ML scoring → SHAP explanations → Feedback generation.
            </p>
            <button onClick={handleAnalyze} disabled={loading} className="btn-primary px-10">
              {loading ? (
                <span className="flex items-center gap-2"><Loader size={16} className="animate-spin" /> Processing…</span>
              ) : 'Run Full Analysis'}
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
