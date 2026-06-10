import clsx from 'clsx'
import type { LucideIcon } from 'lucide-react'

interface Props {
  label: string
  value: string | number
  icon: LucideIcon
  color?: 'indigo' | 'emerald' | 'amber' | 'rose' | 'violet'
  sub?: string
}

const colorMap = {
  indigo: { bg: 'bg-indigo-50', icon: 'text-indigo-600', ring: 'bg-indigo-100' },
  emerald: { bg: 'bg-emerald-50', icon: 'text-emerald-600', ring: 'bg-emerald-100' },
  amber: { bg: 'bg-amber-50', icon: 'text-amber-600', ring: 'bg-amber-100' },
  rose: { bg: 'bg-rose-50', icon: 'text-rose-600', ring: 'bg-rose-100' },
  violet: { bg: 'bg-violet-50', icon: 'text-violet-600', ring: 'bg-violet-100' },
}

export default function StatCard({ label, value, icon: Icon, color = 'indigo', sub }: Props) {
  const c = colorMap[color]
  return (
    <div className="card p-5 flex items-center gap-4">
      <div className={clsx('w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0', c.ring)}>
        <Icon size={22} className={c.icon} />
      </div>
      <div className="min-w-0">
        <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide">{label}</p>
        <p className="text-2xl font-bold text-slate-800 mt-0.5">{value}</p>
        {sub && <p className="text-xs text-slate-400 mt-0.5">{sub}</p>}
      </div>
    </div>
  )
}
