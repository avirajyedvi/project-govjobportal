import axios from 'axios'
import type { Job, JobListResponse, FilterOptions, JobFilters, Setting, DashboardSummary, ScrapeMetric, TimeSeriesPoint, ChatResponse } from '../types'

const api = axios.create({
  baseURL: '/api',
  timeout: 40000,
})

// Jobs
export const fetchJobs = (filters: Partial<JobFilters>) => {
  const params = Object.fromEntries(
    Object.entries(filters).filter(([, v]) => v !== '' && v !== undefined && v !== null)
  )
  return api.get<JobListResponse>('/jobs', { params }).then((r) => r.data)
}

export const fetchJob = (id: string) =>
  api.get<Job>(`/jobs/${id}`).then((r) => r.data)

export const fetchFilterOptions = () =>
  api.get<FilterOptions>('/jobs/filters/options').then((r) => r.data)

export const triggerRefresh = () =>
  api.post('/jobs/refresh').then((r) => r.data)

// Metrics
export const fetchDashboardSummary = () =>
  api.get<DashboardSummary>('/metrics/summary').then((r) => r.data)

export const fetchScrapeHistory = () =>
  api.get<ScrapeMetric[]>('/metrics/scrapes').then((r) => r.data)

export const fetchJobsOverTime = () =>
  api.get<TimeSeriesPoint[]>('/metrics/jobs-over-time').then((r) => r.data)

// Settings
export const fetchSettings = () =>
  api.get<Setting[]>('/settings').then((r) => r.data)

export const fetchProviders = () =>
  api.get<Record<string, { label: string; models: string[] }>>('/settings/providers').then((r) => r.data)

export const saveSetting = (payload: {
  key: string; value: string; provider?: string; model_name?: string; label?: string; is_active?: boolean
}) => api.post<Setting>('/settings', payload).then((r) => r.data)

export const deleteSetting = (key: string) =>
  api.delete(`/settings/${key}`).then((r) => r.data)

// Chat (RAG assistant)
export const sendChatMessage = (message: string) =>
  api.post<ChatResponse>('/chat', { message }).then((r) => r.data)
