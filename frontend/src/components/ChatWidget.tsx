import { useState, useRef, useEffect } from 'react'
import { useMutation } from '@tanstack/react-query'
import { MessageSquare, X, Send, Sparkles, Bot, User, Briefcase, Loader2 } from 'lucide-react'
import { sendChatMessage } from '../api/client'
import type { ChatResponse, ChatSource } from '../types'

interface Message {
  role: 'user' | 'assistant'
  text: string
  mode?: 'demo' | 'live'
  model?: string | null
  sources?: ChatSource[]
  suggestions?: string[]
}

const WELCOME: Message = {
  role: 'assistant',
  text:
    "Hi! I'm the **GoaJobs Assistant**. Ask me about current government jobs — " +
    "deadlines, eligibility, departments, or what suits your education. " +
    "I answer using the live job data in this app.",
  suggestions: [
    'Which jobs are closing soon?',
    'Show health department jobs',
    'What can I apply for with a 12th pass?',
  ],
}

/** Minimal markdown: **bold** + bullet lines. Avoids pulling a markdown lib. */
function renderText(text: string) {
  return text.split('\n').map((line, i) => {
    const trimmed = line.trim()
    const isBullet = trimmed.startsWith('•') || trimmed.startsWith('-')
    const content = isBullet ? trimmed.replace(/^[•-]\s*/, '') : line
    const parts = content.split(/(\*\*[^*]+\*\*)/g).map((p, j) =>
      p.startsWith('**') && p.endsWith('**')
        ? <strong key={j} className="font-semibold text-slate-800">{p.slice(2, -2)}</strong>
        : <span key={j}>{p}</span>
    )
    if (!trimmed) return <div key={i} className="h-2" />
    return isBullet ? (
      <div key={i} className="flex gap-1.5 pl-1">
        <span className="text-primary-500 mt-0.5">•</span>
        <span>{parts}</span>
      </div>
    ) : (
      <p key={i}>{parts}</p>
    )
  })
}

export default function ChatWidget() {
  const [open, setOpen] = useState(false)
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<Message[]>([WELCOME])
  const scrollRef = useRef<HTMLDivElement>(null)

  const mutation = useMutation({
    mutationFn: sendChatMessage,
    onSuccess: (data: ChatResponse) => {
      setMessages((m) => [...m, {
        role: 'assistant',
        text: data.answer,
        mode: data.mode,
        model: data.model,
        sources: data.sources,
        suggestions: data.suggestions,
      }])
    },
    onError: () => {
      setMessages((m) => [...m, {
        role: 'assistant',
        text: "Sorry, I couldn't reach the assistant. Please try again in a moment.",
      }])
    },
  })

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, mutation.isPending])

  const send = (text: string) => {
    const q = text.trim()
    if (!q || mutation.isPending) return
    setMessages((m) => [...m, { role: 'user', text: q }])
    setInput('')
    mutation.mutate(q)
  }

  return (
    <>
      {/* Launcher */}
      {!open && (
        <button
          onClick={() => setOpen(true)}
          className="fixed bottom-6 right-6 z-50 flex items-center gap-2 bg-gradient-to-br from-primary-600 to-violet-600 text-white rounded-full shadow-lg shadow-primary-600/30 px-5 py-3.5 hover:shadow-xl hover:scale-105 transition-all"
        >
          <Sparkles size={18} />
          <span className="font-semibold text-sm">Ask AI</span>
        </button>
      )}

      {/* Panel */}
      {open && (
        <div className="fixed bottom-6 right-6 z-50 w-[400px] max-w-[calc(100vw-3rem)] h-[600px] max-h-[calc(100vh-3rem)] bg-white rounded-2xl shadow-2xl border border-slate-200 flex flex-col overflow-hidden">
          {/* Header */}
          <div className="bg-gradient-to-r from-primary-600 to-violet-600 text-white px-5 py-4 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-full bg-white/20 flex items-center justify-center">
                <Bot size={18} />
              </div>
              <div>
                <p className="font-semibold text-sm leading-tight">GoaJobs Assistant</p>
                <p className="text-white/70 text-xs">Ask about any government job</p>
              </div>
            </div>
            <button onClick={() => setOpen(false)} className="p-1.5 rounded-lg hover:bg-white/15 transition-colors">
              <X size={18} />
            </button>
          </div>

          {/* Messages */}
          <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-4 bg-slate-50">
            {messages.map((msg, i) => (
              <div key={i} className={`flex gap-2.5 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                <div className={`w-7 h-7 rounded-full flex items-center justify-center flex-shrink-0 ${
                  msg.role === 'user' ? 'bg-slate-200 text-slate-600' : 'bg-gradient-to-br from-primary-500 to-violet-500 text-white'
                }`}>
                  {msg.role === 'user' ? <User size={14} /> : <Bot size={14} />}
                </div>
                <div className={`flex flex-col gap-2 max-w-[80%] ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                  <div className={`rounded-2xl px-3.5 py-2.5 text-sm leading-relaxed ${
                    msg.role === 'user'
                      ? 'bg-primary-600 text-white rounded-tr-sm'
                      : 'bg-white border border-slate-100 text-slate-600 rounded-tl-sm shadow-sm'
                  }`}>
                    <div className="space-y-1">{renderText(msg.text)}</div>
                    {msg.mode && (
                      <div className="mt-2 pt-2 border-t border-slate-100 flex items-center gap-1.5">
                        <span className={`text-[10px] px-1.5 py-0.5 rounded font-medium ${
                          msg.mode === 'live' ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'
                        }`}>
                          {msg.mode === 'live' ? `AI · ${msg.model}` : 'Demo mode'}
                        </span>
                        {msg.mode === 'demo' && (
                          <span className="text-[10px] text-slate-400">Add an API key in Settings for AI answers</span>
                        )}
                      </div>
                    )}
                  </div>

                  {/* Source job chips */}
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="flex flex-col gap-1.5 w-full">
                      <p className="text-[10px] text-slate-400 font-medium uppercase tracking-wide">Based on these jobs</p>
                      {msg.sources.slice(0, 4).map((s) => (
                        <div key={s.id} className="flex items-center gap-2 bg-white border border-slate-100 rounded-lg px-2.5 py-1.5 text-xs">
                          <Briefcase size={12} className="text-primary-500 flex-shrink-0" />
                          <span className="font-medium text-slate-700 truncate">{s.title}</span>
                          <span className="text-slate-400 flex-shrink-0">· {s.source_name}</span>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Suggestion chips */}
                  {msg.suggestions && msg.suggestions.length > 0 && msg.role === 'assistant' && (
                    <div className="flex flex-wrap gap-1.5">
                      {msg.suggestions.map((s) => (
                        <button
                          key={s}
                          onClick={() => send(s)}
                          className="text-xs bg-white border border-primary-100 text-primary-600 rounded-full px-3 py-1 hover:bg-primary-50 transition-colors"
                        >
                          {s}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {mutation.isPending && (
              <div className="flex gap-2.5">
                <div className="w-7 h-7 rounded-full bg-gradient-to-br from-primary-500 to-violet-500 text-white flex items-center justify-center flex-shrink-0">
                  <Bot size={14} />
                </div>
                <div className="bg-white border border-slate-100 rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm">
                  <Loader2 size={16} className="animate-spin text-primary-500" />
                </div>
              </div>
            )}
          </div>

          {/* Input */}
          <div className="border-t border-slate-100 p-3 bg-white">
            <div className="flex items-end gap-2">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault()
                    send(input)
                  }
                }}
                placeholder="Ask about jobs, deadlines, eligibility..."
                rows={1}
                className="flex-1 resize-none rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm text-slate-700 focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-primary-300 max-h-24"
              />
              <button
                onClick={() => send(input)}
                disabled={!input.trim() || mutation.isPending}
                className="w-10 h-10 rounded-xl bg-primary-600 text-white flex items-center justify-center hover:bg-primary-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors flex-shrink-0"
              >
                <Send size={16} />
              </button>
            </div>
            <p className="text-[10px] text-slate-400 text-center mt-1.5">
              Answers use live job data · may be incomplete
            </p>
          </div>
        </div>
      )}
    </>
  )
}
