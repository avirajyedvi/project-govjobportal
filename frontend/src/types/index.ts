export interface Job {
  id: string
  title: string
  department: string
  category: string | null
  education_level: string | null
  job_type: string | null
  salary_range: string | null
  location: string | null
  state: string | null
  vacancies: number
  deadline: string | null
  posted_date: string | null
  source_url: string | null
  source_name: string | null
  external_id: string | null
  pdf_url: string | null
  description: string | null
  qualifications: string | null
  status: string
  content_hash: string
  created_at: string
  updated_at: string
}

export interface JobListResponse {
  items: Job[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface FilterOptions {
  departments: string[]
  categories: string[]
  education_levels: string[]
  job_types: string[]
  sources: string[]
}

export interface JobFilters {
  search: string
  department: string
  category: string
  education_level: string
  job_type: string
  source_name: string
  status: string
  page: number
}

export interface Setting {
  id: string
  key: string
  value: string
  provider: string | null
  model_name: string | null
  label: string | null
  is_active: boolean
  created_at: string
}

export interface ScrapeMetric {
  id: string
  source_name: string
  jobs_found: number
  jobs_new: number
  jobs_updated: number
  status: string
  duration_seconds: number
  error_message: string | null
  scraped_at: string
}

export interface DashboardSummary {
  total_jobs: number
  active_jobs: number
  expired_jobs: number
  jobs_by_source: Record<string, number>
  jobs_by_department: Record<string, number>
  jobs_by_type: Record<string, number>
  last_scrape: string | null
  total_scrapes: number
  total_tokens_used: number
  recent_scrapes: ScrapeMetric[]
}

export interface TimeSeriesPoint {
  date: string
  count: number
}

export interface ChatSource {
  id: string
  title: string
  department: string
  source_name: string | null
  deadline: string | null
  vacancies: number | null
}

export interface ChatResponse {
  answer: string
  mode: 'demo' | 'live'
  model: string | null
  sources: ChatSource[]
  suggestions: string[]
}
