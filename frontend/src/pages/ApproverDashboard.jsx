import { useEffect, useState } from 'react'
import api from '../lib/api'
import { useAuth } from '../hooks/useAuth'
import StatusBadge from '../components/StatusBadge'
import toast from 'react-hot-toast'
import {
  CheckCircle, XCircle, RefreshCw, ChevronDown, ChevronUp,
  User, Calendar, Building, AlertTriangle, FileText, Clock
} from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'
import clsx from 'clsx'

function AuditTimeline({ odId }) {
  const [logs, setLogs] = useState([])
  useEffect(() => {
    api.get(`/audit/${odId}`).then(r => setLogs(r.data)).catch(() => {})
  }, [odId])

  if (!logs.length) return <p className="text-xs text-slate-600 py-2">No audit entries yet.</p>

  return (
    <div className="space-y-2 mt-3">
      {logs.map((log) => (
        <div key={log.id} className="flex items-start gap-3">
          <div className="w-1.5 h-1.5 rounded-full bg-brand-500 mt-1.5 flex-shrink-0" />
          <div>
            <p className="text-xs font-semibold text-slate-300">{log.event.replace(/_/g, ' ')}</p>
            <p className="text-xs text-slate-600">
              {log.actor_name} · {log.timestamp ? formatDistanceToNow(new Date(log.timestamp), { addSuffix: true }) : ''}
            </p>
          </div>
        </div>
      ))}
    </div>
  )
}

function RequestCard({ request, onAction }) {
  const [expanded, setExpanded] = useState(false)
  const [remarks, setRemarks] = useState('')
  const [acting, setActing] = useState(false)

  const act = async (action) => {
    setActing(true)
    try { await onAction(request.id, action, remarks) }
    finally { setActing(false) }
  }

  const eventEmoji = { hackathon: '💻', sports: '🏆', industrial_visit: '🏭', paper_presentation: '📄' }

  return (
    <div className={clsx('glass-dark card-hover transition-all duration-300', expanded && 'border-brand-500/20')}>
      {/* Card header */}
      <div className="p-5 flex items-center gap-4">
        <div className="w-11 h-11 rounded-xl bg-brand-600/20 border border-brand-500/20 flex items-center justify-center flex-shrink-0 text-xl">
          {eventEmoji[request.event_type] || '📋'}
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <p className="font-semibold text-white text-sm">{request.event_name || 'Unnamed Event'}</p>
            {request.flags?.length > 0 && (
              <span className="flex items-center gap-1 text-xs text-warn-400">
                <AlertTriangle className="w-3 h-3" /> {request.flags.length} flag(s)
              </span>
            )}
          </div>
          <div className="flex items-center gap-3 mt-2 flex-wrap text-xs text-slate-400">
            <span className="flex items-center gap-1">
              <User className="w-3 h-3 text-slate-500" /> {request.student_name} ({request.student_year || 'N/A'})
            </span>
            <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-white/5 border border-white/10 text-slate-400 uppercase">
              {request.od_category ? request.od_category.replace('_', ' ') : 'External'} OD
            </span>
            {request.is_team && (
              <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-brand-500/20 border border-brand-500/30 text-brand-300 uppercase">
                Team OD
              </span>
            )}
            {request.event_date_start && (
              <span className="flex items-center gap-1">
                <Calendar className="w-3 h-3 text-slate-500" />
                {new Date(request.event_date_start).toLocaleDateString('en-US', { day: 'numeric', month: 'short' })}
                {request.event_date_end && request.event_date_end !== request.event_date_start && ` - ${new Date(request.event_date_end).toLocaleDateString('en-US', { day: 'numeric', month: 'short' })}`}
              </span>
            )}
            {request.od_category === 'internal' && request.time_option && (
              <span className="flex items-center gap-1">
                <Clock className="w-3 h-3 text-slate-500" />
                {request.time_option.replace('_', ' ')}
                {request.time_option === 'half_day' && request.time_start && ` (${request.time_start})`}
                {request.time_option === 'custom' && request.time_start && ` (${request.time_start} - ${request.time_end})`}
              </span>
            )}
            {request.created_at && (
              <span className="flex items-center gap-1 text-slate-500">
                <Clock className="w-3 h-3 text-slate-600" />
                {formatDistanceToNow(new Date(request.created_at), { addSuffix: true })}
              </span>
            )}
          </div>
        </div>

        <div className="flex items-center gap-3 flex-shrink-0">
          <StatusBadge status={request.status} />
          <button onClick={() => setExpanded(!expanded)}
            className="p-1.5 rounded-lg hover:bg-white/10 text-slate-500 hover:text-white transition-colors">
            {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {/* Expanded details */}
      {expanded && (
        <div className="px-5 pb-5 border-t border-white/10 pt-4 space-y-4">
          <div className="grid grid-cols-2 gap-3">
            {request.event_date_start && (
              <div className="glass p-3 rounded-xl">
                <p className="text-xs text-slate-500 flex items-center gap-1 mb-1">
                  <Calendar className="w-3 h-3" /> Date
                </p>
                <p className="text-sm text-white font-medium">
                  {new Date(request.event_date_start).toLocaleDateString()}
                  {request.event_date_end && ` - ${new Date(request.event_date_end).toLocaleDateString()}`}
                </p>
              </div>
            )}
            {request.organizer && (
              <div className="glass p-3 rounded-xl">
                <p className="text-xs text-slate-500 flex items-center gap-1 mb-1">
                  <Building className="w-3 h-3" /> Organizer
                </p>
                <p className="text-sm text-white font-medium truncate">{request.organizer}</p>
              </div>
            )}
          </div>

          <div className="flex items-center gap-3 flex-wrap">
            <span className="text-xs text-slate-500">Verification:</span>
            <StatusBadge status={request.verification_status} />
            <span className="text-xs text-slate-500 ml-2">Eligibility:</span>
            <StatusBadge status={request.eligibility_status} />
          </div>

          {request.is_team && request.team_members && request.team_members.length > 0 && (
            <div className="bg-white/5 border border-white/10 rounded-xl p-4 space-y-2">
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Team Members ({request.team_members.length})</p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {request.team_members.map((member, idx) => (
                  <div key={idx} className="flex items-center gap-2 p-2 rounded-lg bg-white/5 border border-white/5">
                    <div className="w-6 h-6 rounded bg-brand-600/20 text-brand-400 flex items-center justify-center text-xs font-bold">
                      {idx + 1}
                    </div>
                    <div className="min-w-0">
                      <p className="text-xs font-semibold text-white truncate">{member.name}</p>
                      <p className="text-[10px] text-slate-500">{member.roll_number}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {request.flags?.length > 0 && (
            <div className="bg-warn-500/10 border border-warn-500/20 rounded-xl p-3">
              <p className="text-xs font-semibold text-warn-400 mb-1 flex items-center gap-1">
                <AlertTriangle className="w-3 h-3" /> Verification Flags
              </p>
              {request.flags.map((f, i) => (
                <p key={i} className="text-xs text-warn-300">• {f}</p>
              ))}
            </div>
          )}

          <div>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1 flex items-center gap-1">
              <FileText className="w-3 h-3" /> Audit Trail
            </p>
            <AuditTimeline odId={request.id} />
          </div>

          {request.status === 'pending_approval' && (
            <div className="space-y-3 pt-2 border-t border-white/10">
              <div>
                <label className="label text-xs">Remarks (optional)</label>
                <input type="text" className="input-field text-sm py-2"
                  placeholder="Add a note for the student..."
                  value={remarks} onChange={(e) => setRemarks(e.target.value)} />
              </div>
              <div className="flex gap-3">
                <button onClick={() => act('approve')} disabled={acting}
                  className="btn-success flex-1 flex items-center justify-center gap-2 text-sm">
                  <CheckCircle className="w-4 h-4" />
                  {acting ? 'Processing...' : 'Approve'}
                </button>
                <button onClick={() => act('reject')} disabled={acting}
                  className="btn-danger flex-1 flex items-center justify-center gap-2 text-sm">
                  <XCircle className="w-4 h-4" />
                  {acting ? 'Processing...' : 'Reject'}
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default function ApproverDashboard() {
  const { user } = useAuth()
  const [requests, setRequests] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('pending_approval')
  const [yearFilter, setYearFilter] = useState('All')

  const fetchRequests = () => {
    setLoading(true)
    api.get('/requests')
      .then(r => setRequests(r.data))
      .catch(() => toast.error('Failed to load requests'))
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchRequests() }, [])

  const handleAction = async (id, action, remarks) => {
    try {
      const endpoint = action === 'approve' ? `/approve/${id}` : `/reject/${id}`
      const { data } = await api.post(`${endpoint}?remarks=${encodeURIComponent(remarks)}`)
      toast.success(action === 'approve'
        ? data.status === 'approved' ? 'Fully approved! Attendance synced.' : `Forwarded to ${data.next_approver?.replace('_', ' ')}`
        : 'Request rejected.')
      fetchRequests()
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Action failed')
    }
  }

  const roleLabel = {
    class_advisor: 'Class Advisor',
    coordinator: 'Coordinator',
    hod: 'Head of Department',
    admin: 'Administrator',
  }

  let filtered = filter === 'all' ? requests : requests.filter(r => r.status === filter)
  if ((user?.role === 'coordinator' || user?.role === 'hod') && yearFilter !== 'All') {
    filtered = filtered.filter(r => r.student_year === yearFilter)
  }
  const pendingCount = requests.filter(r => r.status === 'pending_approval').length

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Approval Queue</h1>
          <p className="text-slate-400 text-sm mt-1">
            {roleLabel[user?.role] || 'Approver'} · {pendingCount} request{pendingCount !== 1 ? 's' : ''} awaiting your action
          </p>
        </div>
        <button onClick={fetchRequests} className="btn-ghost flex items-center gap-2 text-sm">
          <RefreshCw className="w-4 h-4" /> Refresh
        </button>
      </div>

      {/* Filter tabs */}
      <div className="flex gap-2 flex-wrap">
        {[
          { value: 'pending_approval', label: 'Pending',  count: requests.filter(r => r.status === 'pending_approval').length },
          { value: 'approved',         label: 'Approved', count: requests.filter(r => r.status === 'approved').length },
          { value: 'rejected',         label: 'Rejected', count: requests.filter(r => r.status === 'rejected').length },
          { value: 'all',              label: 'All',      count: requests.length },
        ].map(tab => (
          <button key={tab.value} onClick={() => setFilter(tab.value)}
            className={clsx(
              'px-4 py-2 rounded-xl text-sm font-medium border transition-all duration-200 flex items-center gap-2',
              filter === tab.value
                ? 'bg-brand-600/30 border-brand-500/50 text-brand-300'
                : 'bg-white/5 border-white/10 text-slate-400 hover:text-slate-300 hover:border-white/20'
            )}>
            {tab.label}
            <span className={clsx(
              'px-1.5 py-0.5 rounded-md text-xs font-bold',
              filter === tab.value ? 'bg-brand-500/30 text-brand-300' : 'bg-white/10 text-slate-500'
            )}>{tab.count}</span>
          </button>
        ))}
      </div>

      {/* Year-wise filters for coordinator/HOD */}
      {(user?.role === 'coordinator' || user?.role === 'hod') && (
        <div className="flex gap-2 flex-wrap items-center pt-4 border-t border-white/10">
          <span className="text-xs text-slate-400 mr-2 font-medium">Filter by Year:</span>
          {['All', '1st Year', '2nd Year', '3rd Year'].map(yr => (
            <button
              key={yr}
              onClick={() => {
                setYearFilter(yr)
              }}
              className={clsx(
                'px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all duration-200',
                yearFilter === yr
                  ? 'bg-brand-600/20 border-brand-500/50 text-brand-300'
                  : 'bg-white/5 border-white/10 text-slate-400 hover:text-slate-300 hover:border-white/20'
              )}
            >
              {yr === 'All' ? 'All Years' : yr}
            </button>
          ))}
        </div>
      )}

      {loading ? (
        <div className="space-y-3">
          {[1,2,3].map(i => <div key={i} className="glass-dark h-20 shimmer" />)}
        </div>
      ) : filtered.length === 0 ? (
        <div className="glass-dark p-12 text-center">
          <CheckCircle className="w-10 h-10 text-slate-600 mx-auto mb-3" />
          <p className="text-slate-400 font-medium">No requests in this category</p>
          <p className="text-slate-600 text-sm mt-1">All caught up!</p>
        </div>
      ) : (
        <div className="space-y-3">
          {filtered.map(r => (
            <RequestCard key={r.id} request={r} onAction={handleAction} />
          ))}
        </div>
      )}
    </div>
  )
}
