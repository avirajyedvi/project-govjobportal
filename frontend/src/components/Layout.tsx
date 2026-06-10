import { Outlet } from 'react-router-dom'
import Sidebar from './Sidebar'
import ChatWidget from './ChatWidget'

export default function Layout() {
  return (
    <div className="flex min-h-screen bg-surface">
      <Sidebar />
      <main className="flex-1 ml-60 min-h-screen">
        <Outlet />
      </main>
      <ChatWidget />
    </div>
  )
}
