import { useEffect, useState } from 'react'
import { useAuth } from '../hooks/useAuth'
import api from '../lib/api'
import { RefreshCw, Calendar, Clock, CheckCircle } from 'lucide-react'
import { format } from 'date-fns'
import StatusBadge from '../components/StatusBadge'

export default function PassPage() {
  const { user } = useAuth()
  const [requests, setRequests] = useState([])
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('live') // 'live' | 'past'

  const fetchRequests = () => {
    if (!user?.id) return
    setLoading(true)
    api.get(`/status/${user.id}`)
      .then(r => setRequests(r.data))
      .catch(() => setRequests([]))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchRequests()
  }, [user?.id])

  if (loading) {
    return (
      <div className="max-w-md mx-auto space-y-4 py-8">
        <div className="glass-dark h-64 shimmer rounded-2xl" />
        <div className="glass-dark h-32 shimmer rounded-2xl" />
      </div>
    )
  }

  const approvedRequests = requests.filter(r => r.status === 'approved')
  const currentLiveOD = approvedRequests.length > 0 ? approvedRequests[0] : null
  const pastODs = requests.filter(r => r.id !== currentLiveOD?.id && (r.status === 'approved' || r.status === 'rejected'))

  return (
    <div className="max-w-md mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">My OD</h1>
          <p className="text-slate-400 text-sm mt-1">View your current active OD status and history</p>
        </div>
        <button onClick={fetchRequests} className="p-2 rounded-xl hover:bg-white/5 text-slate-400 hover:text-white transition-colors">
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-white/10">
        <button
          onClick={() => setActiveTab('live')}
          className={`flex-1 pb-3 text-sm font-semibold border-b-2 transition-all duration-200 ${
            activeTab === 'live'
              ? 'border-brand-500 text-white'
              : 'border-transparent text-slate-400 hover:text-slate-300'
          }`}
        >
          Current Live OD
        </button>
        <button
          onClick={() => setActiveTab('past')}
          className={`flex-1 pb-3 text-sm font-semibold border-b-2 transition-all duration-200 ${
            activeTab === 'past'
              ? 'border-brand-500 text-white'
              : 'border-transparent text-slate-400 hover:text-slate-300'
          }`}
        >
          Past ODs
        </button>
      </div>

      {/* Tab Content */}
      <div className="pt-2">
        {activeTab === 'live' ? (
          currentLiveOD ? (
            <div className="glass-dark p-6 border border-brand-500/30 rounded-2xl bg-gradient-to-br from-brand-950/20 via-surface-900 to-surface-900 space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-white/5">
                <div>
                  <p className="text-xs font-semibold text-brand-400 uppercase tracking-wider">Active On-Duty (OD)</p>
                  <h2 className="text-lg font-bold text-white mt-0.5">{currentLiveOD.event_name}</h2>
                </div>
                <CheckCircle className="w-6 h-6 text-accent-400" />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="glass p-3.5 rounded-xl">
                  <p className="text-xs text-slate-500 mb-1">Category</p>
                  <p className="text-sm font-semibold text-white capitalize">
                    {currentLiveOD.od_category ? currentLiveOD.od_category.replace('_', ' ') : 'External'} OD
                  </p>
                </div>
                <div className="glass p-3.5 rounded-xl">
                  <p className="text-xs text-slate-500 mb-1">Event Type</p>
                  <p className="text-sm font-semibold text-white capitalize">
                    {currentLiveOD.event_type ? currentLiveOD.event_type.replace('_', ' ') : 'N/A'}
                  </p>
                </div>
              </div>

              <div className="glass p-4 rounded-xl space-y-3">
                <div className="flex items-center gap-3">
                  <Calendar className="w-4 h-4 text-slate-400 flex-shrink-0" />
                  <div>
                    <p className="text-xs text-slate-500">Dates</p>
                    <p className="text-sm font-semibold text-white">
                      {currentLiveOD.event_date_start ? format(new Date(currentLiveOD.event_date_start), 'dd MMM yyyy') : 'N/A'}
                      {currentLiveOD.event_date_end && currentLiveOD.event_date_end !== currentLiveOD.event_date_start && (
                        <> to {format(new Date(currentLiveOD.event_date_end), 'dd MMM yyyy')}</>
                      )}
                    </p>
                  </div>
                </div>

                {currentLiveOD.od_category === 'internal' && (
                  <div className="flex items-center gap-3 pt-2 border-t border-white/5">
                    <Clock className="w-4 h-4 text-slate-400 flex-shrink-0" />
                    <div>
                      <p className="text-xs text-slate-500">Time / Duration</p>
                      <p className="text-sm font-semibold text-white capitalize">
                        {currentLiveOD.time_option ? currentLiveOD.time_option.replace('_', ' ') : 'Full Day'}
                        {currentLiveOD.time_option === 'half_day' && currentLiveOD.time_start && (
                          <span className="text-xs text-slate-400 ml-1">({currentLiveOD.time_start})</span>
                        )}
                        {currentLiveOD.time_option === 'custom' && currentLiveOD.time_start && (
                          <span className="text-xs text-slate-400 ml-1">({currentLiveOD.time_start} - {currentLiveOD.time_end})</span>
                        )}
                      </p>
                    </div>
                  </div>
                )}
              </div>

              <div className="flex justify-between items-center text-xs text-slate-500 pt-2">
                <span className="truncate max-w-[180px]">Organizer: {currentLiveOD.organizer || 'N/A'}</span>
                <span>OD ID: #{currentLiveOD.id}</span>
              </div>
            </div>
          ) : (
            <div className="glass-dark p-12 text-center border border-white/5 rounded-2xl">
              <CheckCircle className="w-10 h-10 text-slate-600 mx-auto mb-3" />
              <p className="text-slate-400 font-medium">No Active Approved OD</p>
              <p className="text-slate-600 text-sm mt-1">Your approved OD details will be displayed here.</p>
            </div>
          )
        ) : (
          pastODs.length > 0 ? (
            <div className="space-y-3">
              {pastODs.map((r) => (
                <div key={r.id} className="glass-dark p-4 rounded-xl border border-white/5 flex items-center justify-between gap-4 card-hover">
                  <div className="min-w-0 flex-1 space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-white/5 border border-white/10 text-slate-400 uppercase">
                        {r.od_category || 'External'}
                      </span>
                      <span className="text-[10px] text-slate-500">#{r.id}</span>
                    </div>
                    <h3 className="font-semibold text-white text-sm truncate">{r.event_name}</h3>
                    <p className="text-xs text-slate-400">
                      {r.event_date_start ? format(new Date(r.event_date_start), 'dd MMM yyyy') : 'N/A'}
                      {r.od_category === 'internal' && r.time_option && (
                        <span className="text-slate-500"> · {r.time_option.replace('_', ' ')}</span>
                      )}
                    </p>
                  </div>
                  <div className="flex-shrink-0">
                    <StatusBadge status={r.status} />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="glass-dark p-12 text-center border border-white/5 rounded-2xl">
              <Clock className="w-10 h-10 text-slate-600 mx-auto mb-3" />
              <p className="text-slate-400 font-medium">No Past OD Requests</p>
              <p className="text-slate-600 text-sm mt-1">Your completed or past requests will appear here.</p>
            </div>
          )
        )}
      </div>
    </div>
  )
}
