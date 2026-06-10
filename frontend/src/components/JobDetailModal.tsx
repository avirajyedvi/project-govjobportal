import { X, ExternalLink, Building2, Calendar, Users, BookOpen, Briefcase, MapPin, FileText } from 'lucide-react'
import { format, parseISO } from 'date-fns'
import clsx from 'clsx'
import type { Job } from '../types'

interface Props {
  job: Job
  onClose: () => void
}

const FieldRow = ({ icon: Icon, label, value }: { icon: React.ElementType; label: string; value?: string | number | null }) => {
  if (!value) return null
  return (
    <div className="flex items-start gap-3">
      <div className="w-8 h-8 rounded-lg bg-slate-100 flex items-center justify-center flex-shrink-0">
        <Icon size={15} className="text-slate-500" />
      </div>
      <div>
        <p className="text-xs text-slate-400 font-medium uppercase tracking-wide">{label}</p>
        <p className="text-sm text-slate-700 mt-0.5 font-medium">{value}</p>
      </div>
    </div>
  )
}

export default function JobDetailModal({ job, onClose }: Props) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div className="absolute inset-0 bg-slate-900/60 backdrop-blur-sm" onClick={onClose} />

      {/* Modal */}
      <div className="relative bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] flex flex-col overflow-hidden">
        {/* Header gradient bar */}
        <div className="h-1 bg-gradient-to-r from-primary-500 via-violet-500 to-indigo-500" />

        {/* Header */}
        <div className="flex items-start justify-between p-6 border-b border-slate-100">
          <div className="flex-1 min-w-0 pr-4">
            <div className="flex items-center gap-2 mb-1">
              <span className={clsx(
                'badge text-xs border',
                job.source_name === 'CBES' ? 'bg-blue-50 text-blue-700 border-blue-100' :
                job.source_name === 'GPSC' ? 'bg-purple-50 text-purple-700 border-purple-100' :
                job.source_name === 'GSSC' ? 'bg-emerald-50 text-emerald-700 border-emerald-100' :
                'bg-rose-50 text-rose-700 border-rose-100'
              )}>
                {job.source_name}
              </span>
              {job.job_type && (
                <span className="badge bg-slate-100 text-slate-600 text-xs">{job.job_type}</span>
              )}
            </div>
            <h2 className="text-lg font-bold text-slate-900 leading-snug">{job.title}</h2>
            <p className="text-slate-500 text-sm mt-1 flex items-center gap-1">
              <Building2 size={13} /> {job.department}
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg hover:bg-slate-100 text-slate-400 hover:text-slate-600 transition-colors flex-shrink-0"
          >
            <X size={18} />
          </button>
        </div>

        {/* Body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-5">
          {/* Quick stats grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {[
              { label: 'Vacancies', value: job.vacancies, color: 'text-primary-600' },
              { label: 'Location', value: job.location || 'Goa', color: 'text-slate-700' },
              { label: 'Education', value: job.education_level || '—', color: 'text-slate-700' },
              { label: 'Category', value: job.category || '—', color: 'text-slate-700' },
            ].map(({ label, value, color }) => (
              <div key={label} className="bg-slate-50 rounded-lg p-3">
                <p className="text-xs text-slate-400 font-medium">{label}</p>
                <p className={clsx('text-sm font-semibold mt-0.5', color)}>{value}</p>
              </div>
            ))}
          </div>

          {/* Key details */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <FieldRow icon={Calendar} label="Application Deadline" value={job.deadline ? format(parseISO(job.deadline), 'dd MMMM yyyy') : undefined} />
            <FieldRow icon={Calendar} label="Posted Date" value={job.posted_date ? format(parseISO(job.posted_date), 'dd MMMM yyyy') : undefined} />
            <FieldRow icon={Briefcase} label="Job Type" value={job.job_type} />
            <FieldRow icon={MapPin} label="Salary Range" value={job.salary_range} />
          </div>

          {/* Description */}
          {job.description && (
            <div>
              <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wide mb-2">About this role</h4>
              <p className="text-sm text-slate-600 leading-relaxed bg-slate-50 rounded-lg p-4">{job.description}</p>
            </div>
          )}

          {/* Qualifications */}
          {job.qualifications && (
            <div>
              <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wide mb-2">Qualifications</h4>
              <p className="text-sm text-slate-600 leading-relaxed bg-slate-50 rounded-lg p-4">{job.qualifications}</p>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-6 border-t border-slate-100 flex items-center justify-between gap-3">
          <p className="text-xs text-slate-400">Source: {job.source_name} · Goa Government</p>
          <div className="flex items-center gap-2">
            {job.pdf_url && (
              <a
                href={job.pdf_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn-secondary text-sm"
              >
                <FileText size={14} /> Official PDF
              </a>
            )}
            {job.source_url && (
              <a
                href={job.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn-primary text-sm"
              >
                View Official Posting <ExternalLink size={14} />
              </a>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
