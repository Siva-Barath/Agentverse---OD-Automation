import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import api from '../lib/api'
import StatusBadge from '../components/StatusBadge'
import { Upload, QrCode, Clock, CheckCircle, XCircle, AlertTriangle, TrendingUp, Calendar } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'

function StatCard({ icon: Icon, label, value, color }) {
  return (
    <div className="glass-dark p-5 card-hover">
      <div className="flex items-center justify-between mb-3">
        <span className="text-sm text-slate-400">{label}</span>
        <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${color}`}>
          <Icon className="w-4 h-4" />
        </div>
      </div>
      <p className="text-2xl font-bold text-white">{value}</p>
    </div>
  )
}

export default function StudentDashboard() {
  const { user } = useAuth()
  const [requests, setRequests] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!user?.id) return
    api.get(`/status/${user.id}`)
      .then(r => setRequests(r.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [user?.id])

  const stats = {
    total:    requests.length,
    approved: requests.filter(r => r.status === 'approved').length,
    pending:  requests.filter(r => ['submitted','under_review','pending_approval'].includes(r.status)).length,
    rejected: requests.filter(r => r.status === 'rejected').length,
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">
            Good {new Date().getHours() < 12 ? 'morning' : 'afternoon'}, {user?.name ? user.name.split(' ')[0] : 'Student'} 👋
          </h1>
          <p className="text-slate-400 text-sm mt-1">Track your OD requests and download your QR pass</p>
        </div>
        <Link to="/submit" className="btn-primary flex items-center gap-2">
          <Upload className="w-4 h-4" />
          New OD Request
        </Link>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon={TrendingUp}    label="Total Requests" value={stats.total}    color="bg-brand-600/20 text-brand-400" />
        <StatCard icon={CheckCircle}   label="Approved"       value={stats.approved} color="bg-accent-600/20 text-accent-400" />
        <StatCard icon={Clock}         label="Pending"        value={stats.pending}  color="bg-warn-500/20 text-warn-400" />
        <StatCard icon={XCircle}       label="Rejected"       value={stats.rejected} color="bg-danger-600/20 text-danger-400" />
      </div>

      {/* Quick actions */}
      {stats.approved > 0 && (
        <div className="glass-dark p-5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-accent-600/20 border border-accent-500/30 flex items-center justify-center">
              <QrCode className="w-5 h-5 text-accent-400" />
            </div>
            <div>
              <p className="font-semibold text-white text-sm">QR Pass Available</p>
              <p className="text-xs text-slate-400">Your approved OD pass is ready to download</p>
            </div>
          </div>
          <Link to="/pass" className="btn-success text-sm">View Pass</Link>
        </div>
      )}

      {/* Requests table */}
      <div>
        <h2 className="text-lg font-semibold text-white mb-4">My OD Requests</h2>
        {loading ? (
          <div className="space-y-3">
            {[1,2,3].map(i => <div key={i} className="glass-dark h-16 shimmer" />)}
          </div>
        ) : requests.length === 0 ? (
          <div className="glass-dark p-12 text-center">
            <Calendar className="w-10 h-10 text-slate-600 mx-auto mb-3" />
            <p className="text-slate-400 font-medium">No OD requests yet</p>
            <p className="text-slate-600 text-sm mt-1">Submit your first proof document to get started</p>
            <Link to="/submit" className="btn-primary inline-flex items-center gap-2 mt-4 text-sm">
              <Upload className="w-4 h-4" /> Submit Proof
            </Link>
          </div>
        ) : (
          <div className="space-y-3">
            {requests.map((r) => (
              <div key={r.id} className="glass-dark p-4 card-hover flex items-center justify-between gap-4">
                <div className="flex items-center gap-4 min-w-0">
                  <div className="w-10 h-10 rounded-xl bg-brand-600/20 border border-brand-500/20 flex items-center justify-center flex-shrink-0">
                    <span className="text-lg">
                      {{ hackathon: '💻', sports: '🏆', industrial_visit: '🏭', paper_presentation: '📄' }[r.event_type] || '📋'}
                    </span>
                  </div>
                  <div className="min-w-0">
                    <p className="font-semibold text-white text-sm truncate">{r.event_name || 'Unnamed Event'}</p>
                    <p className="text-xs text-slate-500 mt-0.5">
                      {r.created_at ? formatDistanceToNow(new Date(r.created_at), { addSuffix: true }) : ''}
                      {r.current_approver_role && ` · Awaiting ${r.current_approver_role.replace('_', ' ')}`}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-3 flex-shrink-0">
                  {r.flags?.length > 0 && (
                    <AlertTriangle className="w-4 h-4 text-warn-400" title={r.flags.join(', ')} />
                  )}
                  <StatusBadge status={r.status} />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
