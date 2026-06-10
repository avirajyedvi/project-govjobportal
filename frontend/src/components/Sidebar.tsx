import { NavLink } from 'react-router-dom'
import { Briefcase, LayoutDashboard, Settings, MapPin, RefreshCw } from 'lucide-react'
import clsx from 'clsx'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { triggerRefresh } from '../api/client'

const navItems = [
  { to: '/',          icon: Briefcase,      label: 'Jobs'      },
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/settings',  icon: Settings,        label: 'Settings'  },
]

export default function Sidebar() {
  const qc = useQueryClient()
  const refreshMutation = useMutation({
    mutationFn: triggerRefresh,
    onSuccess: () => {
      setTimeout(() => qc.invalidateQueries(), 3000)
    },
  })

  return (
    <aside className="fixed inset-y-0 left-0 w-60 bg-sidebar flex flex-col z-20">
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-6 border-b border-white/10">
        <div className="w-8 h-8 rounded-lg bg-primary-500 flex items-center justify-center flex-shrink-0">
          <MapPin size={16} className="text-white" />
        </div>
        <div>
          <p className="text-white font-semibold text-sm leading-tight">GoaJobs</p>
          <p className="text-slate-400 text-xs">Government Portal</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                isActive
                  ? 'bg-primary-600 text-white'
                  : 'text-slate-300 hover:bg-sidebar-hover hover:text-white'
              )
            }
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Refresh button */}
      <div className="px-3 pb-4">
        <button
          onClick={() => refreshMutation.mutate()}
          disabled={refreshMutation.isPending}
          className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium
                     text-slate-300 hover:bg-sidebar-hover hover:text-white transition-colors disabled:opacity-50"
        >
          <RefreshCw size={18} className={refreshMutation.isPending ? 'animate-spin' : ''} />
          {refreshMutation.isPending ? 'Refreshing...' : 'Refresh Data'}
        </button>
        <p className="text-xs text-slate-500 px-3 mt-2">Auto-refresh every 24h</p>
      </div>
    </aside>
  )
}
