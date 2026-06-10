import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, Loader2, Frown, ChevronLeft, ChevronRight } from 'lucide-react'
import { fetchJobs, fetchFilterOptions } from '../api/client'
import JobCard from '../components/JobCard'
import FilterPanel from '../components/FilterPanel'
import JobDetailModal from '../components/JobDetailModal'
import type { JobFilters, Job } from '../types'

const DEFAULT_FILTERS: JobFilters = {
  search: '',
  department: '',
  category: '',
  education_level: '',
  job_type: '',
  source_name: '',
  status: 'active',
  page: 1,
}

export default function JobsPage() {
  const [filters, setFilters] = useState<JobFilters>(DEFAULT_FILTERS)
  const [selectedJob, setSelectedJob] = useState<Job | null>(null)

  const updateFilters = (partial: Partial<JobFilters>) =>
    setFilters((prev) => ({ ...prev, ...partial }))

  const { data, isLoading, isError } = useQuery({
    queryKey: ['jobs', filters],
    queryFn: () => fetchJobs({ ...filters, page_size: 12 } as any),
    placeholderData: (prev) => prev,
  })

  const { data: options } = useQuery({
    queryKey: ['filter-options'],
    queryFn: fetchFilterOptions,
    staleTime: Infinity,
  })

  return (
    <div className="flex flex-col min-h-screen">
      {/* Page header */}
      <div className="bg-white border-b border-slate-100 px-8 py-5 flex items-center justify-between gap-4 sticky top-0 z-10">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Government Jobs — Goa</h1>
          <p className="text-slate-400 text-sm mt-0.5">
            {data ? `${data.total} positions found` : 'Loading...'}
          </p>
        </div>

        {/* Search */}
        <div className="relative w-full max-w-sm">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            placeholder="Search jobs, departments..."
            value={filters.search}
            onChange={(e) => updateFilters({ search: e.target.value, page: 1 })}
            className="input pl-9"
          />
        </div>
      </div>

      {/* Content */}
      <div className="flex flex-1 gap-6 p-6">
        {/* Filter panel */}
        <aside className="w-56 flex-shrink-0">
          <FilterPanel
            filters={filters}
            onChange={updateFilters}
            options={options}
            onReset={() => setFilters(DEFAULT_FILTERS)}
          />
        </aside>

        {/* Job grid */}
        <div className="flex-1 min-w-0">
          {isLoading ? (
            <div className="flex items-center justify-center h-64">
              <Loader2 className="animate-spin text-primary-500" size={32} />
            </div>
          ) : isError ? (
            <div className="flex flex-col items-center justify-center h-64 text-slate-400 gap-3">
              <Frown size={40} />
              <p className="text-sm">Failed to load jobs. Is the backend running?</p>
            </div>
          ) : !data?.items.length ? (
            <div className="flex flex-col items-center justify-center h-64 text-slate-400 gap-3">
              <Frown size={40} />
              <p className="text-sm">No jobs match your filters.</p>
              <button onClick={() => setFilters(DEFAULT_FILTERS)} className="btn-secondary text-sm">
                Clear filters
              </button>
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
                {data.items.map((job) => (
                  <JobCard key={job.id} job={job} onClick={() => setSelectedJob(job)} />
                ))}
              </div>

              {/* Pagination */}
              {data.total_pages > 1 && (
                <div className="flex items-center justify-center gap-3 mt-8">
                  <button
                    disabled={filters.page <= 1}
                    onClick={() => updateFilters({ page: filters.page - 1 })}
                    className="btn-secondary disabled:opacity-40"
                  >
                    <ChevronLeft size={16} /> Prev
                  </button>
                  <span className="text-sm text-slate-500">
                    Page {data.page} of {data.total_pages}
                  </span>
                  <button
                    disabled={filters.page >= data.total_pages}
                    onClick={() => updateFilters({ page: filters.page + 1 })}
                    className="btn-secondary disabled:opacity-40"
                  >
                    Next <ChevronRight size={16} />
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {selectedJob && (
        <JobDetailModal job={selectedJob} onClose={() => setSelectedJob(null)} />
      )}
    </div>
  )
}
