import { useState, useEffect, useRef } from 'react'
import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import api from '../lib/api'
import {
  LayoutDashboard, Upload, QrCode, CheckSquare,
  LogOut, GraduationCap, Bell, ChevronRight
} from 'lucide-react'
import clsx from 'clsx'

const studentLinks = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/submit',    icon: Upload,          label: 'Submit OD Proof' },
  { to: '/pass',      icon: QrCode,          label: 'My OD' },
]

const approverLinks = [
  { to: '/approver', icon: CheckSquare, label: 'Approval Queue' },
]

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const links = user?.role === 'student' ? studentLinks : approverLinks

  const [notifications, setNotifications] = useState([])
  const [isDropdownOpen, setIsDropdownOpen] = useState(false)
  const dropdownRef = useRef(null)

  useEffect(() => {
    if (user && user.role === 'student') {
      fetchNotifications()
      // Poll every 30 seconds for new notifications
      const interval = setInterval(fetchNotifications, 30000)
      return () => clearInterval(interval)
    }
  }, [user])

  useEffect(() => {
    function handleClickOutside(event) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsDropdownOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  const fetchNotifications = async () => {
    try {
      const res = await api.get('/notifications')
      setNotifications(res.data)
    } catch (err) {
      console.error('Error fetching notifications:', err)
    }
  }

  const markAllAsRead = async () => {
    try {
      await api.post('/notifications/read')
      setNotifications(prev => prev.map(n => ({ ...n, is_read: true })))
    } catch (err) {
      console.error('Error marking notifications as read:', err)
    }
  }

  const markAsRead = async (id) => {
    try {
      await api.post('/notifications/read', { notification_id: id })
      setNotifications(prev => prev.map(n => n.id === id ? { ...n, is_read: true } : n))
    } catch (err) {
      console.error('Error marking notification as read:', err)
    }
  }

  const unreadCount = notifications.filter(n => !n.is_read).length

  const roleColors = {
    student: 'text-brand-400',
    class_advisor: 'text-accent-400',
    coordinator: 'text-warn-400',
    hod: 'text-purple-400',
    admin: 'text-danger-400',
  }

  const roleLabels = {
    student: 'Student',
    class_advisor: 'Class Advisor',
    coordinator: 'Coordinator',
    hod: 'Head of Department',
    admin: 'Administrator',
  }

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className="w-64 flex-shrink-0 flex flex-col border-r border-white/10 bg-surface-900/60 backdrop-blur-xl">
        {/* Logo */}
        <div className="p-6 border-b border-white/10">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-brand-600/30 border border-brand-500/30 flex items-center justify-center">
              <GraduationCap className="w-5 h-5 text-brand-400" />
            </div>
            <div>
              <p className="font-bold text-white text-sm leading-tight">OD Sync</p>
              <p className="text-xs text-slate-500">Autonomous System</p>
            </div>
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 p-4 space-y-1">
          {links.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) => clsx('sidebar-link', isActive && 'active')}
            >
              <Icon className="w-4 h-4 flex-shrink-0" />
              <span className="text-sm">{label}</span>
            </NavLink>
          ))}
        </nav>

        {/* User card */}
        <div className="p-4 border-t border-white/10">
          <div className="glass p-3 mb-3">
            <p className="text-sm font-semibold text-white truncate">{user?.name}</p>
            <p className={clsx('text-xs font-medium mt-0.5', roleColors[user?.role])}>
              {roleLabels[user?.role] || user?.role}
            </p>
            <p className="text-xs text-slate-500 truncate mt-0.5">{user?.email}</p>
          </div>
          <button
            onClick={() => { logout(); navigate('/login') }}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-xl text-slate-400
                       hover:text-danger-400 hover:bg-danger-600/10 transition-all duration-200 text-sm"
          >
            <LogOut className="w-4 h-4" />
            Sign out
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto">
        {/* Top bar */}
        <header className="sticky top-0 z-10 flex items-center justify-between px-8 py-4
                           border-b border-white/10 bg-surface-950/80 backdrop-blur-xl">
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <span>OD Sync</span>
            <ChevronRight className="w-3 h-3" />
            <span className="text-slate-300">{roleLabels[user?.role]}</span>
          </div>
          {user?.role === 'student' && (
            <div className="relative" ref={dropdownRef}>
              <button
                onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                className="relative p-2 rounded-xl hover:bg-white/5 transition-colors"
              >
                <Bell className="w-4 h-4 text-slate-400" />
                {unreadCount > 0 && (
                  <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 bg-brand-500 rounded-full" />
                )}
              </button>

              {isDropdownOpen && (
                <div className="absolute right-0 mt-2 w-80 rounded-2xl bg-surface-900 border border-white/10 shadow-2xl p-4 z-50 animate-in fade-in slide-in-from-top-2 duration-200">
                  <div className="flex items-center justify-between mb-3 pb-2 border-b border-white/5">
                    <h3 className="font-semibold text-white text-sm">Notifications</h3>
                    {unreadCount > 0 && (
                      <button
                        onClick={markAllAsRead}
                        className="text-xs text-brand-400 hover:text-brand-300 font-medium transition-colors"
                      >
                        Mark all read
                      </button>
                    )}
                  </div>
                  <div className="max-h-60 overflow-y-auto space-y-2 pr-1">
                    {notifications.length === 0 ? (
                      <p className="text-xs text-slate-400 text-center py-4">No notifications yet.</p>
                    ) : (
                      notifications.map((n) => (
                        <div
                          key={n.id}
                          onClick={() => {
                            if (!n.is_read) markAsRead(n.id)
                          }}
                          className={clsx(
                            'p-2.5 rounded-lg border text-left cursor-pointer transition-all duration-200',
                            n.is_read
                              ? 'bg-transparent border-white/5 text-slate-400'
                              : 'bg-white/5 border-brand-500/20 text-white hover:bg-white/10'
                          )}
                        >
                          <p className="text-xs leading-normal">{n.message}</p>
                          <span className="text-[10px] text-slate-500 block mt-1">
                            {new Date(n.created_at).toLocaleDateString()} {new Date(n.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                          </span>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
          )}
        </header>

        <div className="p-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
