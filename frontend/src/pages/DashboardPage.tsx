import { useQuery } from '@tanstack/react-query'
import {
  BarChart, Bar, PieChart, Pie, Cell, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from 'recharts'
import { Briefcase, CheckCircle2, Clock, Database, Zap, Activity, AlertCircle } from 'lucide-react'
import { format, parseISO } from 'date-fns'
import { fetchDashboardSummary, fetchJobsOverTime } from '../api/client'
import StatCard from '../components/StatCard'

const COLORS = ['#6366f1', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444', '#3b82f6', '#ec4899']

const StatusBadge = ({ status }: { status: string }) => {
  const map: Record<string, string> = {
    success: 'bg-emerald-100 text-emerald-700',
    failed: 'bg-red-100 text-red-700',
    partial: 'bg-amber-100 text-amber-700',
    SEED: 'bg-slate-100 text-slate-600',
  }
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${map[status] || 'bg-slate-100 text-slate-600'}`}>
      {status}
    </span>
  )
}

export default function DashboardPage() {
  const { data: summary, isLoading } = useQuery({
    queryKey: ['dashboard-summary'],
    queryFn: fetchDashboardSummary,
    refetchInterval: 30_000,
  })

  const { data: timeSeries } = useQuery({
    queryKey: ['jobs-over-time'],
    queryFn: fetchJobsOverTime,
  })

  if (isLoading || !summary) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-10 w-10 border-2 border-primary-500 border-t-transparent" />
      </div>
    )
  }

  const deptData = Object.entries(summary.jobs_by_department)
    .map(([name, value]) => ({ name, value }))
    .slice(0, 8)

  const sourceData = Object.entries(summary.jobs_by_source)
    .map(([name, value]) => ({ name, value }))

  const typeData = Object.entries(summary.jobs_by_type)
    .map(([name, value]) => ({ name, value }))

  return (
    <div className="flex flex-col min-h-screen">
      {/* Header */}
      <div className="bg-white border-b border-slate-100 px-8 py-5">
        <h1 className="text-xl font-bold text-slate-900">Dashboard</h1>
        <p className="text-slate-400 text-sm mt-0.5">
          Observability · Scrape metrics · Token usage
        </p>
      </div>

      <div className="p-6 space-y-6">
        {/* KPI cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard label="Total Jobs" value={summary.total_jobs} icon={Briefcase} color="indigo" />
          <StatCard label="Active Jobs" value={summary.active_jobs} icon={CheckCircle2} color="emerald" sub="Currently open" />
          <StatCard label="Scrape Runs" value={summary.total_scrapes} icon={Activity} color="violet" />
          <StatCard
            label="Tokens Used"
            value={summary.total_tokens_used.toLocaleString()}
            icon={Zap}
            color="amber"
            sub="Across all LLM calls"
          />
        </div>

        {/* Last scrape banner */}
        {summary.last_scrape ? (
          <div className="flex items-center gap-3 bg-emerald-50 border border-emerald-100 rounded-xl px-5 py-3">
            <CheckCircle2 size={18} className="text-emerald-600 flex-shrink-0" />
            <p className="text-sm text-emerald-700">
              Last scrape completed{' '}
              <strong>{format(parseISO(summary.last_scrape), 'dd MMM yyyy, HH:mm')}</strong> IST.
              Next automatic run in 24 hours.
            </p>
          </div>
        ) : (
          <div className="flex items-center gap-3 bg-amber-50 border border-amber-100 rounded-xl px-5 py-3">
            <Clock size={18} className="text-amber-600 flex-shrink-0" />
            <p className="text-sm text-amber-700">
              No live scrape run yet. Using seeded data. Click <strong>Refresh Data</strong> in the sidebar to trigger a scrape.
            </p>
          </div>
        )}

        {/* Charts row 1 */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Department bar chart */}
          <div className="card p-5 lg:col-span-2">
            <h3 className="text-sm font-semibold text-slate-700 mb-4">Jobs by Department</h3>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={deptData} margin={{ left: -10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#94a3b8' }} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} tickLine={false} axisLine={false} />
                <Tooltip
                  contentStyle={{ border: 'none', borderRadius: 8, boxShadow: '0 4px 12px rgba(0,0,0,0.08)', fontSize: 12 }}
                />
                <Bar dataKey="value" fill="#6366f1" radius={[4, 4, 0, 0]} name="Jobs" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Source pie chart */}
          <div className="card p-5">
            <h3 className="text-sm font-semibold text-slate-700 mb-4">Jobs by Source</h3>
            <ResponsiveContainer width="100%" height={180}>
              <PieChart>
                <Pie data={sourceData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={70} paddingAngle={3}>
                  {sourceData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ border: 'none', borderRadius: 8, boxShadow: '0 4px 12px rgba(0,0,0,0.08)', fontSize: 12 }} />
                <Legend iconSize={10} iconType="circle" wrapperStyle={{ fontSize: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Charts row 2 */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Jobs over time */}
          {timeSeries && timeSeries.length > 0 && (
            <div className="card p-5 lg:col-span-2">
              <h3 className="text-sm font-semibold text-slate-700 mb-4">Jobs Added Over Time</h3>
              <ResponsiveContainer width="100%" height={180}>
                <LineChart data={timeSeries}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#94a3b8' }} tickLine={false} />
                  <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ border: 'none', borderRadius: 8, boxShadow: '0 4px 12px rgba(0,0,0,0.08)', fontSize: 12 }} />
                  <Line type="monotone" dataKey="count" stroke="#6366f1" strokeWidth={2} dot={{ fill: '#6366f1', r: 3 }} name="Jobs" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Job type donut */}
          <div className="card p-5">
            <h3 className="text-sm font-semibold text-slate-700 mb-4">By Job Type</h3>
            <ResponsiveContainer width="100%" height={180}>
              <PieChart>
                <Pie data={typeData} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={45} outerRadius={70} paddingAngle={3}>
                  {typeData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ border: 'none', borderRadius: 8, boxShadow: '0 4px 12px rgba(0,0,0,0.08)', fontSize: 12 }} />
                <Legend iconSize={10} iconType="circle" wrapperStyle={{ fontSize: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Scrape history table */}
        <div className="card overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-100 flex items-center gap-2">
            <Database size={16} className="text-slate-400" />
            <h3 className="text-sm font-semibold text-slate-700">Recent Scrape Runs</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-100">
                  {['Source', 'Status', 'Found', 'New', 'Updated', 'Duration', 'Scraped At'].map((h) => (
                    <th key={h} className="text-left text-xs font-semibold text-slate-400 uppercase tracking-wide px-5 py-3">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {summary.recent_scrapes.map((s) => (
                  <tr key={s.id} className="border-b border-slate-50 hover:bg-slate-50/50 transition-colors">
                    <td className="px-5 py-3 font-medium text-slate-700">{s.source_name}</td>
                    <td className="px-5 py-3"><StatusBadge status={s.status} /></td>
                    <td className="px-5 py-3 text-slate-600">{s.jobs_found}</td>
                    <td className="px-5 py-3 text-emerald-600 font-medium">+{s.jobs_new}</td>
                    <td className="px-5 py-3 text-slate-600">{s.jobs_updated}</td>
                    <td className="px-5 py-3 text-slate-500">{s.duration_seconds.toFixed(2)}s</td>
                    <td className="px-5 py-3 text-slate-400 text-xs">
                      {format(parseISO(s.scraped_at), 'dd MMM, HH:mm')}
                    </td>
                  </tr>
                ))}
                {summary.recent_scrapes.length === 0 && (
                  <tr>
                    <td colSpan={7} className="px-5 py-8 text-center text-slate-400 text-sm">
                      No scrape runs recorded yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}
