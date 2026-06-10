import { Building2, Calendar, Users, ExternalLink, Bookmark } from 'lucide-react'
import { format, parseISO, isPast } from 'date-fns'
import clsx from 'clsx'
import type { Job } from '../types'

const SOURCE_COLORS: Record<string, string> = {
  CBES: 'bg-blue-50 text-blue-700 border-blue-100',
  GPSC: 'bg-purple-50 text-purple-700 border-purple-100',
  GSSC: 'bg-emerald-50 text-emerald-700 border-emerald-100',
  NHM:  'bg-rose-50 text-rose-700 border-rose-100',
}

const TYPE_COLORS: Record<string, string> = {
  Regular:    'bg-green-50 text-green-700',
  Contract:   'bg-amber-50 text-amber-700',
  Deputation: 'bg-indigo-50 text-indigo-700',
  Temporary:  'bg-orange-50 text-orange-700',
  'Walk-in':  'bg-cyan-50 text-cyan-700',
}

interface Props {
  job: Job
  onClick: () => void
}

export default function JobCard({ job, onClick }: Props) {
  const isExpiringSoon = job.deadline
    ? (new Date(job.deadline).getTime() - Date.now()) / (1000 * 60 * 60 * 24) <= 7
    : false
  const isExpired = job.deadline ? isPast(parseISO(job.deadline)) : false

  return (
    <div
      onClick={onClick}
      className={clsx(
        'card p-5 cursor-pointer hover:shadow-card-hover transition-all duration-200 group',
        'flex flex-col gap-4 relative overflow-hidden',
        isExpired && 'opacity-60'
      )}
    >
      {/* Top gradient accent */}
      <div className="absolute top-0 left-0 right-0 h-0.5 bg-gradient-to-r from-primary-500 to-violet-500 opacity-0 group-hover:opacity-100 transition-opacity" />

      {/* Header row */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-slate-800 text-sm leading-snug line-clamp-2 group-hover:text-primary-600 transition-colors">
            {job.title}
          </h3>
          <div className="flex items-center gap-1.5 mt-1.5 text-slate-500 text-xs">
            <Building2 size={12} />
            <span className="truncate">{job.department}</span>
          </div>
        </div>
        <span className={clsx('badge border text-xs flex-shrink-0', SOURCE_COLORS[job.source_name || ''] || 'bg-slate-100 text-slate-600 border-slate-200')}>
          {job.source_name}
        </span>
      </div>

      {/* Tags row */}
      <div className="flex flex-wrap gap-1.5">
        {job.job_type && (
          <span className={clsx('badge text-xs', TYPE_COLORS[job.job_type] || 'bg-slate-100 text-slate-600')}>
            {job.job_type}
          </span>
        )}
        {job.education_level && (
          <span className="badge bg-slate-100 text-slate-600 text-xs">{job.education_level}</span>
        )}
        {job.category && (
          <span className="badge bg-primary-50 text-primary-700 text-xs">{job.category}</span>
        )}
      </div>

      {/* Footer row */}
      <div className="flex items-center justify-between text-xs text-slate-500 pt-1 border-t border-slate-50">
        <div className="flex items-center gap-1.5">
          <Users size={12} />
          <span>{job.vacancies} {job.vacancies === 1 ? 'vacancy' : 'vacancies'}</span>
        </div>
        {job.deadline && (
          <div className={clsx('flex items-center gap-1', isExpiringSoon && !isExpired ? 'text-amber-600 font-medium' : '', isExpired ? 'text-red-400 line-through' : '')}>
            <Calendar size={12} />
            <span>{isExpired ? 'Expired' : `Deadline: ${format(parseISO(job.deadline), 'dd MMM yyyy')}`}</span>
          </div>
        )}
      </div>
    </div>
  )
}
