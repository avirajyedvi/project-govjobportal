import { X, SlidersHorizontal } from 'lucide-react'
import type { FilterOptions, JobFilters } from '../types'

interface Props {
  filters: JobFilters
  onChange: (f: Partial<JobFilters>) => void
  options?: FilterOptions
  onReset: () => void
}

const SelectField = ({
  label, value, options, onChange,
}: { label: string; value: string; options: string[]; onChange: (v: string) => void }) => (
  <div>
    <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wide mb-1.5">
      {label}
    </label>
    <div className="relative">
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="select pr-8 text-slate-700"
      >
        <option value="">All</option>
        {options.map((o) => (
          <option key={o} value={o}>{o}</option>
        ))}
      </select>
      <div className="pointer-events-none absolute inset-y-0 right-2.5 flex items-center">
        <svg className="w-4 h-4 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </div>
    </div>
  </div>
)

const activeFilters = (filters: JobFilters) =>
  Object.entries(filters).filter(([k, v]) => v && !['page', 'status'].includes(k)).length

export default function FilterPanel({ filters, onChange, options, onReset }: Props) {
  const active = activeFilters(filters)

  return (
    <div className="card p-5 space-y-5">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <SlidersHorizontal size={15} className="text-slate-500" />
          <span className="text-sm font-semibold text-slate-700">Filters</span>
          {active > 0 && (
            <span className="badge bg-primary-100 text-primary-700 text-xs">{active}</span>
          )}
        </div>
        {active > 0 && (
          <button onClick={onReset} className="text-xs text-slate-400 hover:text-primary-600 flex items-center gap-1 transition-colors">
            <X size={12} /> Reset
          </button>
        )}
      </div>

      <SelectField
        label="Department"
        value={filters.department}
        options={options?.departments || []}
        onChange={(v) => onChange({ department: v, page: 1 })}
      />

      <SelectField
        label="Category"
        value={filters.category}
        options={options?.categories || []}
        onChange={(v) => onChange({ category: v, page: 1 })}
      />

      <SelectField
        label="Education Level"
        value={filters.education_level}
        options={options?.education_levels || []}
        onChange={(v) => onChange({ education_level: v, page: 1 })}
      />

      <SelectField
        label="Job Type"
        value={filters.job_type}
        options={options?.job_types || []}
        onChange={(v) => onChange({ job_type: v, page: 1 })}
      />

      <SelectField
        label="Source"
        value={filters.source_name}
        options={options?.sources || []}
        onChange={(v) => onChange({ source_name: v, page: 1 })}
      />

      {/* Status toggle */}
      <div>
        <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wide mb-1.5">Status</label>
        <div className="flex gap-2">
          {['active', 'expired', ''].map((s) => (
            <button
              key={s}
              onClick={() => onChange({ status: s, page: 1 })}
              className={`flex-1 py-1.5 text-xs rounded-lg font-medium border transition-colors ${
                filters.status === s
                  ? 'bg-primary-600 text-white border-primary-600'
                  : 'bg-white text-slate-600 border-slate-200 hover:border-primary-300'
              }`}
            >
              {s === '' ? 'All' : s.charAt(0).toUpperCase() + s.slice(1)}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
