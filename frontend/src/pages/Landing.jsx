import { useNavigate } from 'react-router-dom'
import { Briefcase, User, Brain, ShieldCheck, BarChart3 } from 'lucide-react'

const features = [
  { icon: Brain, title: 'NLP Analysis', desc: 'Deep transcript analysis with NLTK for keyword, sentiment & communication scoring.' },
  { icon: ShieldCheck, title: 'Bias-Free', desc: 'Gender and name scrubbing ensures fair, explainable decisions for every candidate.' },
  { icon: BarChart3, title: 'SHAP Explainability', desc: 'Every decision comes with transparent, human-readable reasons powered by SHAP.' },
]

export default function Landing() {
  const navigate = useNavigate()
  return (
    <div className="min-h-screen bg-gray-950 flex flex-col">
      {/* Hero */}
      <div className="flex-1 flex flex-col items-center justify-center px-4 py-16 text-center animate-fade-in">
        <div className="inline-flex items-center gap-2 bg-brand-900/40 border border-brand-700 text-brand-300 text-sm font-medium px-4 py-1.5 rounded-full mb-6">
          <Brain size={14} /> AI-Powered Interview Evaluation
        </div>
        <h1 className="text-5xl md:text-6xl font-extrabold text-white mb-4 leading-tight">
          Explainable Interview<br/>
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-400 to-purple-400">
            Rejection Insights
          </span>
        </h1>
        <p className="text-gray-400 text-lg max-w-xl mb-12">
          Leverage NLP + Machine Learning to evaluate interviews fairly, predict outcomes,
          and explain every decision — transparently.
        </p>

        {/* Role Selection */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-2xl w-full">
          <button
            onClick={() => navigate('/login?role=admin')}
            className="group card flex flex-col items-center gap-4 p-8 hover:border-brand-600 hover:shadow-brand-600/20 hover:shadow-xl transition-all duration-300 cursor-pointer"
          >
            <div className="w-16 h-16 rounded-2xl bg-brand-600/20 flex items-center justify-center group-hover:bg-brand-600/40 transition">
              <Briefcase size={32} className="text-brand-400" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-white mb-1">Recruiter</h2>
              <p className="text-gray-400 text-sm">Upload transcripts, view analytics, manage candidates.</p>
            </div>
            <span className="btn-primary text-sm w-full text-center">Enter as Recruiter →</span>
          </button>

          <button
            onClick={() => navigate('/login?role=candidate')}
            className="group card flex flex-col items-center gap-4 p-8 hover:border-purple-600 hover:shadow-purple-600/20 hover:shadow-xl transition-all duration-300 cursor-pointer"
          >
            <div className="w-16 h-16 rounded-2xl bg-purple-600/20 flex items-center justify-center group-hover:bg-purple-600/40 transition">
              <User size={32} className="text-purple-400" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-white mb-1">Candidate</h2>
              <p className="text-gray-400 text-sm">View your evaluation result, explanations & improvement tips.</p>
            </div>
            <span className="bg-purple-700 hover:bg-purple-800 text-white font-semibold py-2.5 px-6 rounded-xl text-sm w-full text-center">
              Enter as Candidate →
            </span>
          </button>
        </div>
      </div>

      {/* Features */}
      <div className="bg-gray-900/50 border-t border-gray-800 py-12 px-4">
        <div className="max-w-4xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-6">
          {features.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="flex flex-col items-center text-center gap-3">
              <div className="w-12 h-12 rounded-xl bg-brand-600/20 flex items-center justify-center">
                <Icon size={22} className="text-brand-400" />
              </div>
              <h3 className="font-semibold text-white">{title}</h3>
              <p className="text-gray-400 text-sm">{desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
