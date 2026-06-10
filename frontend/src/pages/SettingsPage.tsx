import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Key, Plus, Trash2, Check, Eye, EyeOff, Cpu, Save, Info } from 'lucide-react'
import { fetchSettings, fetchProviders, saveSetting, deleteSetting } from '../api/client'
import type { Setting } from '../types'

const PROVIDER_ICONS: Record<string, string> = {
  openai: '🟢',
  anthropic: '🟣',
  groq: '🔵',
  ollama: '🟡',
}

export default function SettingsPage() {
  const qc = useQueryClient()
  const [showForm, setShowForm] = useState(false)
  const [revealKeys, setRevealKeys] = useState<Record<string, boolean>>({})
  const [form, setForm] = useState({ key: '', value: '', provider: '', model_name: '', label: '' })
  const [saved, setSaved] = useState(false)

  const { data: settings = [] } = useQuery({ queryKey: ['settings'], queryFn: fetchSettings })
  const { data: providers = {} } = useQuery({ queryKey: ['providers'], queryFn: fetchProviders })

  const saveMutation = useMutation({
    mutationFn: saveSetting,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['settings'] })
      setForm({ key: '', value: '', provider: '', model_name: '', label: '' })
      setShowForm(false)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: deleteSetting,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['settings'] }),
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!form.key || !form.value) return
    saveMutation.mutate({
      key: form.key,
      value: form.value,
      provider: form.provider || undefined,
      model_name: form.model_name || undefined,
      label: form.label || undefined,
    })
  }

  const handleProviderChange = (provider: string) => {
    const models = providers[provider]?.models || []
    setForm((f) => ({
      ...f,
      provider,
      key: provider ? `${provider}_api_key` : f.key,
      label: provider ? `${providers[provider]?.label} API Key` : f.label,
      model_name: models[0] || '',
    }))
  }

  return (
    <div className="flex flex-col min-h-screen">
      {/* Header */}
      <div className="bg-white border-b border-slate-100 px-8 py-5 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Settings</h1>
          <p className="text-slate-400 text-sm mt-0.5">Manage LLM API keys and application configuration</p>
        </div>
        {saved && (
          <div className="flex items-center gap-2 bg-emerald-50 border border-emerald-100 rounded-lg px-4 py-2 text-emerald-700 text-sm font-medium">
            <Check size={16} /> Saved successfully
          </div>
        )}
      </div>

      <div className="p-6 max-w-4xl space-y-6">

        {/* Info banner */}
        <div className="flex items-start gap-3 bg-blue-50 border border-blue-100 rounded-xl px-5 py-4">
          <Info size={16} className="text-blue-500 flex-shrink-0 mt-0.5" />
          <div className="text-sm text-blue-700">
            <p className="font-medium mb-0.5">API Key Storage</p>
            <p>Keys are stored in PostgreSQL. In production, enable encryption by setting <code className="bg-blue-100 px-1 rounded text-xs">ENCRYPT_SECRETS=true</code> in your environment.</p>
          </div>
        </div>

        {/* Provider cards */}
        <div>
          <h2 className="text-sm font-semibold text-slate-700 mb-3 flex items-center gap-2">
            <Cpu size={15} className="text-slate-400" /> LLM Providers
          </h2>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {Object.entries(providers).map(([key, p]) => {
              const isConfigured = settings.some((s) => s.provider === key && s.is_active)
              return (
                <div
                  key={key}
                  className={`card p-4 cursor-pointer transition-all hover:shadow-card-hover ${
                    isConfigured ? 'border-emerald-200 bg-emerald-50/30' : 'hover:border-primary-200'
                  }`}
                  onClick={() => {
                    setShowForm(true)
                    handleProviderChange(key)
                  }}
                >
                  <div className="text-2xl mb-2">{PROVIDER_ICONS[key] || '⚙️'}</div>
                  <p className="text-sm font-semibold text-slate-700">{p.label}</p>
                  <p className="text-xs text-slate-400 mt-0.5">{p.models.length} models</p>
                  {isConfigured && (
                    <div className="flex items-center gap-1 mt-2 text-xs text-emerald-600 font-medium">
                      <Check size={11} /> Configured
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>

        {/* Add key form */}
        {showForm && (
          <div className="card p-6">
            <h3 className="text-sm font-semibold text-slate-700 mb-4 flex items-center gap-2">
              <Key size={15} className="text-slate-400" /> Add / Update API Key
            </h3>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wide mb-1.5">Provider</label>
                  <div className="relative">
                    <select
                      value={form.provider}
                      onChange={(e) => handleProviderChange(e.target.value)}
                      className="select pr-8 text-slate-700"
                    >
                      <option value="">Select provider</option>
                      {Object.entries(providers).map(([k, p]) => (
                        <option key={k} value={k}>{p.label}</option>
                      ))}
                    </select>
                    <div className="pointer-events-none absolute inset-y-0 right-2.5 flex items-center">
                      <svg className="w-4 h-4 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                      </svg>
                    </div>
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wide mb-1.5">Model</label>
                  <div className="relative">
                    <select
                      value={form.model_name}
                      onChange={(e) => setForm((f) => ({ ...f, model_name: e.target.value }))}
                      className="select pr-8 text-slate-700"
                    >
                      <option value="">Select model</option>
                      {(providers[form.provider]?.models || []).map((m) => (
                        <option key={m} value={m}>{m}</option>
                      ))}
                    </select>
                    <div className="pointer-events-none absolute inset-y-0 right-2.5 flex items-center">
                      <svg className="w-4 h-4 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                      </svg>
                    </div>
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wide mb-1.5">Settings Key</label>
                  <input
                    className="input text-slate-700"
                    placeholder="e.g. openai_api_key"
                    value={form.key}
                    onChange={(e) => setForm((f) => ({ ...f, key: e.target.value }))}
                    required
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wide mb-1.5">Label</label>
                  <input
                    className="input text-slate-700"
                    placeholder="e.g. OpenAI Production Key"
                    value={form.label}
                    onChange={(e) => setForm((f) => ({ ...f, label: e.target.value }))}
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wide mb-1.5">API Key</label>
                <div className="relative">
                  <input
                    type={revealKeys['new'] ? 'text' : 'password'}
                    className="input pr-10 text-slate-700 font-mono"
                    placeholder="sk-..."
                    value={form.value}
                    onChange={(e) => setForm((f) => ({ ...f, value: e.target.value }))}
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setRevealKeys((r) => ({ ...r, new: !r.new }))}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                  >
                    {revealKeys['new'] ? <EyeOff size={15} /> : <Eye size={15} />}
                  </button>
                </div>
              </div>

              <div className="flex gap-3 pt-1">
                <button type="submit" disabled={saveMutation.isPending} className="btn-primary">
                  <Save size={15} />
                  {saveMutation.isPending ? 'Saving...' : 'Save Key'}
                </button>
                <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">
                  Cancel
                </button>
              </div>
            </form>
          </div>
        )}

        {!showForm && (
          <button onClick={() => setShowForm(true)} className="btn-secondary w-full justify-center py-3 border-dashed">
            <Plus size={16} /> Add New API Key
          </button>
        )}

        {/* Existing keys */}
        {settings.length > 0 && (
          <div className="card overflow-hidden">
            <div className="px-5 py-4 border-b border-slate-100">
              <h3 className="text-sm font-semibold text-slate-700 flex items-center gap-2">
                <Key size={15} className="text-slate-400" /> Saved API Keys
              </h3>
            </div>
            <div className="divide-y divide-slate-50">
              {settings.map((s: Setting) => (
                <div key={s.id} className="flex items-center gap-4 px-5 py-4">
                  <div className="text-xl">{PROVIDER_ICONS[s.provider || ''] || '⚙️'}</div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-semibold text-slate-700">{s.label || s.key}</p>
                    <div className="flex items-center gap-2 mt-0.5">
                      <p className="text-xs font-mono text-slate-400">{s.value}</p>
                      {s.model_name && (
                        <span className="badge bg-slate-100 text-slate-500 text-xs">{s.model_name}</span>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={`badge text-xs ${s.is_active ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-100 text-slate-500'}`}>
                      {s.is_active ? 'Active' : 'Inactive'}
                    </span>
                    <button
                      onClick={() => { if (confirm(`Delete key "${s.key}"?`)) deleteMutation.mutate(s.key) }}
                      className="p-1.5 rounded-lg hover:bg-red-50 text-slate-400 hover:text-red-500 transition-colors"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Scraping config info */}
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-slate-700 mb-3">Scraping Configuration</h3>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {[
              { label: 'Refresh Interval', value: '24 hours' },
              { label: 'Sources', value: 'CBES, GPSC, GSSC, NHM' },
              { label: 'pgVector', value: 'Enabled (RAG ready)' },
              { label: 'Mode', value: 'Production' },
            ].map(({ label, value }) => (
              <div key={label} className="bg-slate-50 rounded-lg p-3">
                <p className="text-xs text-slate-400 font-medium">{label}</p>
                <p className="text-sm font-semibold text-slate-700 mt-0.5">{value}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
