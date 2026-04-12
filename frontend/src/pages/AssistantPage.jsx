import { useState, useRef, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { MessageSquare, Send, User, Bot, Loader } from 'lucide-react'
import toast from 'react-hot-toast'
import { useAuth } from '../hooks/useAuth.jsx'
import { askAssistant } from '../services/api'

export default function AssistantPage() {
  const navigate = useNavigate()
  const { user } = useAuth()
  
  const [messages, setMessages] = useState([
    { role: 'assistant', text: `Hello ${user?.username || ''}! I am your AI Interview Assistant powered by Gemini. ${user?.role === 'candidate' ? 'I can help you review your performance, suggest areas to improve, or conduct a mock interview Q&A.' : 'I can help you review candidate reports and find the perfect match.'}` }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async (e) => {
    e.preventDefault()
    if (!input.trim()) return

    const userMessage = input.trim()
    setMessages(prev => [...prev, { role: 'user', text: userMessage }])
    setInput('')
    setLoading(true)

    try {
      // Pass the previous chat history as context
      const contextString = `You are a helpful AI Assistant for an interview evaluation platform. The user logging in right now is a ${user?.role === 'candidate' ? 'Candidate seeking to improve their interview skills' : 'Recruiter looking to evaluate candidates'}.\n` + messages.map(m => `${m.role === 'user' ? 'User' : 'Assistant'}: ${m.text}`).join('\n')
      
      const res = await askAssistant({ message: userMessage, context: contextString })
      setMessages(prev => [...prev, { role: 'assistant', text: res.data.reply }])
    } catch (err) {
      const msg = err.response?.data?.detail || 'Failed to get response from Assistant'
      toast.error(msg)
      setMessages(prev => [...prev, { role: 'assistant', text: `Error: ${msg}` }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-950 p-6 flex flex-col" style={{ height: '100dvh' }}>
      <div className="max-w-4xl mx-auto w-full flex flex-col" style={{ height: '100%' }}>
        <button onClick={() => navigate(-1)} className="text-gray-500 hover:text-gray-300 text-sm mb-4 self-start">
          ← Back
        </button>
        
        <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden flex flex-col shadow-2xl" style={{ flex: 1, minHeight: 0 }}>
          <div className="bg-gray-800 p-4 border-b border-gray-700 flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-brand-600/30 flex items-center justify-center">
              <Bot size={20} className="text-brand-400" />
            </div>
            <div>
              <h2 className="text-white font-semibold flex items-center gap-2">Gemini AI Assistant</h2>
              <p className="text-xs text-brand-400 font-medium">Online</p>
            </div>
          </div>

          <div className="flex-grow p-6 overflow-y-auto space-y-6">
            {messages.map((msg, idx) => (
              <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`flex gap-3 max-w-[80%] ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                  <div className={`w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center mt-1 
                    ${msg.role === 'user' ? 'bg-gray-700' : 'bg-brand-600/20'}`}>
                    {msg.role === 'user' ? <User size={14} className="text-gray-300" /> : <Bot size={14} className="text-brand-400" />}
                  </div>
                  <div className={`p-4 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap ${
                    msg.role === 'user' 
                    ? 'bg-brand-600 text-white rounded-tr-sm' 
                    : 'bg-gray-800 text-gray-200 border border-gray-700 rounded-tl-sm'
                  }`}>
                    {msg.text}
                  </div>
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex justify-start">
                <div className="flex gap-3">
                  <div className="w-8 h-8 rounded-full bg-brand-600/20 flex items-center justify-center">
                    <Bot size={14} className="text-brand-400" />
                  </div>
                  <div className="p-4 rounded-2xl bg-gray-800 text-gray-400 text-sm border border-gray-700 rounded-tl-sm flex items-center gap-2">
                    <Loader size={14} className="animate-spin" /> Thinking...
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <form onSubmit={handleSend} className="p-4 bg-gray-900 border-t border-gray-800">
            <div className="relative flex items-center">
              <input
                autoFocus
                type="text"
                placeholder="Ask about candidate analysis, interview questions, etc..."
                className="w-full bg-gray-800 text-white rounded-xl py-4 pl-5 pr-14 outline-none border border-gray-700 focus:border-brand-500 transition-colors"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={loading}
              />
              <button 
                type="submit" 
                disabled={loading || !input.trim()}
                className="absolute right-2 top-1/2 -translate-y-1/2 w-10 h-10 bg-brand-600 hover:bg-brand-500 rounded-lg flex items-center justify-center text-white transition disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Send size={18} className="translate-x-[-1px] translate-y-[1px]" />
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}
