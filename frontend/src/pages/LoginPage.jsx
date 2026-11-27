import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { GraduationCap, Eye, EyeOff, Zap, Shield, Bot, ArrowRight, CheckCircle } from 'lucide-react'
import toast from 'react-hot-toast'
import clsx from 'clsx'

const DEMO_ACCOUNTS = [
  { label: 'Student',       email: 'alice@college.edu',  color: 'from-brand-600/20 to-brand-500/10 border-brand-500/30 hover:border-brand-400/60 active:scale-95 transition-all duration-300 ease-out cursor-pointer',  dot: 'bg-brand-400',   role: 'student' },
  { label: 'Class Advisor', email: 'priya@college.edu',  color: 'from-accent-600/20 to-accent-500/10 border-accent-500/30 hover:border-accent-400/60 active:scale-95 transition-all duration-300 ease-out cursor-pointer', dot: 'bg-accent-400',  role: 'advisor' },
  { label: 'Coordinator',   email: 'rajan@college.edu',  color: 'from-warn-500/20 to-warn-400/10 border-warn-500/30 hover:border-warn-400/60 active:scale-95 transition-all duration-300 ease-out cursor-pointer',         dot: 'bg-warn-400',    role: 'coord' },
  { label: 'HOD',           email: 'meena@college.edu',  color: 'from-purple-600/20 to-purple-500/10 border-purple-500/30 hover:border-purple-400/60 active:scale-95 transition-all duration-300 ease-out cursor-pointer', dot: 'bg-purple-400',  role: 'hod' },
]

const FEATURES = [
  { icon: Bot,    title: '4 AI Agents',         desc: 'Verify, route, sync & generate passes autonomously' },
  { icon: Zap,    title: 'Zero Paper Routing',  desc: 'Digital approval chain — Class Advisor to HOD' },
  { icon: Shield, title: 'Immutable Audit Log', desc: 'Every action timestamped and cryptographically signed' },
]

export default function LoginPage() {
  const { login, loading } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPw, setShowPw] = useState(false)
  const [activeDemo, setActiveDemo] = useState(null)

  const handleSubmit = async (e) => {
    e.preventDefault()
    const result = await login(email, password)
    if (result.ok) { toast.success('Welcome back!'); navigate('/') }
    else toast.error(result.error)
  }

  const quickLogin = async (acc) => {
    setActiveDemo(acc.email)
    const result = await login(acc.email, 'password123')
    setActiveDemo(null)
    if (result.ok) { toast.success(`Signed in as ${acc.label}`); navigate('/') }
    else toast.error(result.error)
  }

  return (
    <div className="min-h-screen flex overflow-hidden">

      {/* ── LEFT PANEL ─────────────────────────────────────────────── */}
      <div className="hidden lg:flex lg:w-[55%] flex-col relative overflow-hidden bg-surface-950">

        {/* Layered background glows */}
        <div className="absolute inset-0 bg-grid-pattern opacity-20 pointer-events-none" />
        <div className="absolute -top-32 -left-32 w-[600px] h-[600px] bg-brand-600/15 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute bottom-0 right-0 w-[400px] h-[400px] bg-accent-500/10 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[300px] h-[300px] bg-brand-500/5 rounded-full blur-2xl pointer-events-none" />

        {/* Content */}
        <div className="relative flex flex-col h-full p-14 justify-between">

          {/* Logo */}
          <div className="flex items-center gap-4">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center shadow-lg shadow-brand-900/50">
              <GraduationCap className="w-7 h-7 text-white" />
            </div>
            <div>
              <p className="font-extrabold text-white text-xl tracking-tight">OD Sync</p>
              <p className="text-xs text-slate-500 font-medium">Autonomous Attendance System</p>
            </div>
          </div>

          {/* Hero text */}
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-brand-600/20 border border-brand-500/30 mb-8">
              <span className="w-2 h-2 rounded-full bg-brand-400 animate-pulse" />
              <span className="text-xs font-semibold text-brand-300 uppercase tracking-wider">AI-Powered · Multi-Agent</span>
            </div>

            <h1 className="text-6xl font-black text-white leading-[1.05] tracking-tight mb-6">
              No more<br />
              <span className="bg-gradient-to-r from-brand-400 via-brand-300 to-accent-400 bg-clip-text text-transparent">
                absent marks
              </span><br />
              for OD students.
            </h1>

            <p className="text-slate-400 text-xl leading-relaxed max-w-lg">
              Upload proof once. Four AI agents verify, route approvals, sync attendance, and issue a QR pass — all before Period 1.
            </p>
          </div>

          {/* Feature cards */}
          <div className="space-y-3">
            {FEATURES.map(({ icon: Icon, title, desc }) => (
              <div key={title} className="flex items-center gap-4 glass px-5 py-4 w-full">
                <div className="w-9 h-9 rounded-xl bg-brand-600/30 border border-brand-500/30 flex items-center justify-center flex-shrink-0">
                  <Icon className="w-4 h-4 text-brand-400" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-white">{title}</p>
                  <p className="text-xs text-slate-500 mt-0.5">{desc}</p>
                </div>
                <CheckCircle className="w-4 h-4 text-accent-400 ml-auto flex-shrink-0" />
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ── RIGHT PANEL ────────────────────────────────────────────── */}
      <div className="flex-1 flex flex-col justify-center relative bg-surface-950 lg:bg-surface-900/50">

        {/* Subtle right-side glow */}
        <div className="absolute top-0 right-0 w-96 h-96 bg-brand-600/5 rounded-full blur-3xl pointer-events-none" />

        <div className="relative w-full max-w-lg mx-auto px-8 py-12">

          {/* Mobile logo */}
          <div className="flex items-center gap-3 mb-10 lg:hidden">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center">
              <GraduationCap className="w-5 h-5 text-white" />
            </div>
            <p className="font-extrabold text-white text-lg">OD Sync</p>
          </div>

          {/* Heading */}
          <div className="mb-10">
            <h2 className="text-4xl font-black text-white mb-2 tracking-tight">Welcome back</h2>
            <p className="text-slate-400 text-base">Sign in to your portal</p>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-5 mb-8">
            <div>
              <label className="block text-sm font-semibold text-slate-300 mb-2">Email address</label>
              <input
                type="email"
                className="input-field text-base py-4"
                placeholder="you@college.edu"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-300 mb-2">Password</label>
              <div className="relative">
                <input
                  type={showPw ? 'text' : 'password'}
                  className="input-field text-base py-4 pr-14"
                  placeholder="••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPw(!showPw)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300 transition-colors"
                >
                  {showPw ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-gradient-to-r from-brand-600 to-brand-500 hover:from-brand-500 hover:to-brand-400
                         text-white font-bold py-4 px-6 rounded-xl transition-all duration-300 ease-out
                         shadow-lg shadow-brand-900/20 hover:shadow-brand-600/30 hover:-translate-y-0.5
                         active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed
                         flex items-center justify-center gap-2 text-base"
            >
              {loading && !activeDemo ? (
                <span className="flex items-center gap-2">
                  <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Signing in...
                </span>
              ) : (
                <span className="flex items-center gap-2">
                  Sign in <ArrowRight className="w-4 h-4" />
                </span>
              )}
            </button>
          </form>

          {/* Divider */}
          <div className="flex items-center gap-4 mb-6">
            <div className="flex-1 h-px bg-white/10" />
            <span className="text-xs text-slate-600 font-medium uppercase tracking-wider">Quick demo access</span>
            <div className="flex-1 h-px bg-white/10" />
          </div>

          {/* Demo account grid */}
          <div className="grid grid-cols-2 gap-3 mb-4">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                onClick={() => quickLogin(acc)}
                disabled={loading}
                className={clsx(
                  'relative bg-gradient-to-br border rounded-xl px-4 py-4 text-left',
                  'transition-all duration-300 ease-out hover:-translate-y-0.5 hover:shadow-lg',
                  'disabled:opacity-50 disabled:cursor-not-allowed group',
                  acc.color
                )}
              >
                {activeDemo === acc.email && (
                  <div className="absolute inset-0 flex items-center justify-center rounded-xl bg-black/30">
                    <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  </div>
                )}
                <div className="flex items-center gap-2 mb-1">
                  <span className={clsx('w-2 h-2 rounded-full flex-shrink-0', acc.dot)} />
                  <p className="text-sm font-bold text-white">{acc.label}</p>
                </div>
                <p className="text-xs text-slate-400 truncate pl-4">{acc.email}</p>
              </button>
            ))}
          </div>

          <p className="text-center text-xs text-slate-600">
            All demo accounts use password: <span className="text-slate-400 font-mono font-semibold">password123</span>
          </p>
        </div>
      </div>
    </div>
  )
}
