import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import api from '../lib/api'
import toast from 'react-hot-toast'
import { Upload, FileText, X, CheckCircle, Loader, Bot, Zap } from 'lucide-react'
import clsx from 'clsx'

const EVENT_TYPES = [
  { value: 'hackathon',          label: '💻 Hackathon' },
  { value: 'sports',             label: '🏆 Sports / Tournament' },
  { value: 'industrial_visit',   label: '🏭 Industrial Visit' },
  { value: 'paper_presentation', label: '📄 Paper Presentation' },
  { value: 'other',              label: '📋 Other' },
]

const PIPELINE_STEPS = [
  { id: 1, label: 'Document Verification',  desc: 'OCR + LLM extracts event details',       icon: Bot },
  { id: 2, label: 'Policy Check',           desc: 'Eligibility & routing determined',        icon: CheckCircle },
  { id: 3, label: 'Approval Dispatch',      desc: 'Approvers notified via email/WhatsApp',   icon: Zap },
]

export default function SubmitProof() {
  const navigate = useNavigate()
  const [eventName, setEventName] = useState('')
  const [eventType, setEventType] = useState('hackathon')
  const [file, setFile] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [submitted, setSubmitted] = useState(false)
  const [activeStep, setActiveStep] = useState(0)
  
  // Customization fields
  const [eventDateStart, setEventDateStart] = useState('')
  const [eventDateEnd, setEventDateEnd] = useState('')
  const [odCategory, setOdCategory] = useState('external') // 'internal' | 'external'
  const [timeOption, setTimeOption] = useState('full_day') // 'full_day' | 'half_day' | 'custom'
  const [halfDaySession, setHalfDaySession] = useState('Morning Session (FN)')
  const [timeStart, setTimeStart] = useState('')
  const [timeEnd, setTimeEnd] = useState('')

  // Team OD fields
  const [isTeam, setIsTeam] = useState(false)
  const [teamMembers, setTeamMembers] = useState([])

  const addTeamMember = () => {
    setTeamMembers([...teamMembers, { name: '', rollNumber: '' }])
  }

  const removeTeamMember = (index) => {
    const updated = [...teamMembers]
    updated.splice(index, 1)
    setTeamMembers(updated)
  }

  const handleTeamMemberChange = (index, field, value) => {
    const updated = [...teamMembers]
    updated[index][field] = value
    setTeamMembers(updated)
  }

  const onDrop = useCallback((accepted) => {
    if (accepted[0]) setFile(accepted[0])
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'], 'image/*': ['.png', '.jpg', '.jpeg', '.webp'] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  })

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!file) { toast.error('Please upload a proof document'); return }

    setSubmitting(true)
    // Animate pipeline steps
    for (let i = 1; i <= 3; i++) {
      await new Promise(r => setTimeout(r, 700))
      setActiveStep(i)
    }

    try {
      const form = new FormData()
      form.append('event_name', eventName)
      form.append('event_type', eventType)
      form.append('file', file)
      
      if (eventDateStart) form.append('event_date_start', eventDateStart)
      if (eventDateEnd) form.append('event_date_end', eventDateEnd)
      form.append('od_category', odCategory)
      
      if (odCategory === 'internal') {
        form.append('time_option', timeOption)
        if (timeOption === 'half_day') {
          form.append('time_start', halfDaySession)
        } else if (timeOption === 'custom') {
          form.append('time_start', timeStart)
          form.append('time_end', timeEnd)
        }
      }

      // Add Team details
      form.append('is_team', isTeam)
      if (isTeam && teamMembers.length > 0) {
        const serializedMembers = teamMembers.map(m => ({
          name: m.name,
          roll_number: m.rollNumber
        }))
        form.append('team_members', JSON.stringify(serializedMembers))
      }

      await api.post('/submit-proof', form)
      setSubmitted(true)
      toast.success('OD request submitted! Agents are processing your proof.')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Submission failed')
      setActiveStep(0)
    } finally {
      setSubmitting(false)
    }
  }

  if (submitted) {
    return (
      <div className="max-w-lg mx-auto text-center py-16">
        <div className="w-20 h-20 rounded-full bg-accent-600/20 border border-accent-500/30 flex items-center justify-center mx-auto mb-6">
          <CheckCircle className="w-10 h-10 text-accent-400" />
        </div>
        <h2 className="text-2xl font-bold text-white mb-2">Request Submitted!</h2>
        <p className="text-slate-400 mb-8">
          Your proof is being processed by the AI verification pipeline.
          You'll be notified once approvers act on it.
        </p>
        <div className="flex gap-3 justify-center">
          <button onClick={() => navigate('/dashboard')} className="btn-primary">View Dashboard</button>
          <button onClick={() => {
            setSubmitted(false)
            setFile(null)
            setEventName('')
            setActiveStep(0)
            setEventDateStart('')
            setEventDateEnd('')
            setOdCategory('external')
            setTimeOption('full_day')
            setTimeStart('')
            setTimeEnd('')
            setIsTeam(false)
            setTeamMembers([])
          }}
            className="btn-ghost">Submit Another</button>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-white">Submit OD Proof</h1>
        <p className="text-slate-400 text-sm mt-1">Upload your event proof and let the AI pipeline handle the rest</p>
      </div>

      {/* Pipeline preview */}
      <div className="glass-dark p-5">
        <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-4">AI Pipeline</p>
        <div className="flex items-center gap-2">
          {PIPELINE_STEPS.map((step, idx) => {
            const Icon = step.icon
            const done = activeStep > step.id
            const active = activeStep === step.id
            return (
              <div key={step.id} className="flex items-center gap-2 flex-1">
                <div className={clsx(
                  'flex items-center gap-2 flex-1 p-3 rounded-xl border transition-all duration-500',
                  done   && 'bg-accent-600/20 border-accent-500/30',
                  active && 'bg-brand-600/20 border-brand-500/30 animate-pulse',
                  !done && !active && 'bg-white/5 border-white/10'
                )}>
                  {active ? (
                    <Loader className="w-4 h-4 text-brand-400 animate-spin flex-shrink-0" />
                  ) : (
                    <Icon className={clsx('w-4 h-4 flex-shrink-0', done ? 'text-accent-400' : 'text-slate-600')} />
                  )}
                  <div className="min-w-0">
                    <p className={clsx('text-xs font-semibold truncate', done ? 'text-accent-300' : active ? 'text-brand-300' : 'text-slate-500')}>
                      {step.label}
                    </p>
                  </div>
                </div>
                {idx < PIPELINE_STEPS.length - 1 && (
                  <div className={clsx('w-4 h-px flex-shrink-0', done ? 'bg-accent-500' : 'bg-white/10')} />
                )}
              </div>
            )
          })}
        </div>
      </div>

      {/* Form */}
      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="glass-dark p-6 space-y-5">
          <div>
            <label className="label">Event Name</label>
            <input type="text" className="input-field" placeholder="e.g. Hackathon 2024"
              value={eventName} onChange={(e) => setEventName(e.target.value)} required />
          </div>

          <div>
            <label className="label">Event Type</label>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
              {EVENT_TYPES.map((t) => (
                <button key={t.value} type="button"
                  onClick={() => setEventType(t.value)}
                  className={clsx(
                    'px-3 py-2.5 rounded-xl border text-sm font-medium transition-all duration-200 text-left',
                    eventType === t.value
                      ? 'bg-brand-600/30 border-brand-500/50 text-brand-300'
                      : 'bg-white/5 border-white/10 text-slate-400 hover:border-white/20 hover:text-slate-300'
                  )}>
                  {t.label}
                </button>
              ))}
            </div>
          </div>

          {/* Date Range: Start date and End date pickers */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="label">Start Date</label>
              <input
                type="date"
                className="input-field text-white"
                value={eventDateStart}
                onChange={(e) => setEventDateStart(e.target.value)}
                required
              />
            </div>
            <div>
              <label className="label">End Date</label>
              <input
                type="date"
                className="input-field text-white"
                value={eventDateEnd}
                onChange={(e) => setEventDateEnd(e.target.value)}
                required
              />
            </div>
          </div>

          {/* OD Category Selection */}
          <div>
            <label className="label">OD Category</label>
            <div className="flex gap-4">
              <label className="flex items-center gap-2 text-slate-300 text-sm cursor-pointer">
                <input
                  type="radio"
                  name="odCategory"
                  value="external"
                  checked={odCategory === 'external'}
                  onChange={() => setOdCategory('external')}
                  className="text-brand-500 focus:ring-brand-500 bg-surface-900 border-white/10"
                />
                External OD
              </label>
              <label className="flex items-center gap-2 text-slate-300 text-sm cursor-pointer">
                <input
                  type="radio"
                  name="odCategory"
                  value="internal"
                  checked={odCategory === 'internal'}
                  onChange={() => setOdCategory('internal')}
                  className="text-brand-500 focus:ring-brand-500 bg-surface-900 border-white/10"
                />
                Internal OD
              </label>
            </div>
          </div>

          {/* If Internal OD, show Options */}
          {odCategory === 'internal' && (
            <div className="p-4 rounded-xl bg-white/5 border border-white/10 space-y-4 animate-in fade-in slide-in-from-top-1 duration-200">
              <div>
                <label className="label">Time Required</label>
                <div className="flex gap-4">
                  <label className="flex items-center gap-2 text-slate-300 text-sm cursor-pointer">
                    <input
                      type="radio"
                      name="timeOption"
                      value="full_day"
                      checked={timeOption === 'full_day'}
                      onChange={() => setTimeOption('full_day')}
                      className="text-brand-500 focus:ring-brand-500 bg-surface-900 border-white/10"
                    />
                    Full Day
                  </label>
                  <label className="flex items-center gap-2 text-slate-300 text-sm cursor-pointer">
                    <input
                      type="radio"
                      name="timeOption"
                      value="half_day"
                      checked={timeOption === 'half_day'}
                      onChange={() => setTimeOption('half_day')}
                      className="text-brand-500 focus:ring-brand-500 bg-surface-900 border-white/10"
                    />
                    Half Day
                  </label>
                  <label className="flex items-center gap-2 text-slate-300 text-sm cursor-pointer">
                    <input
                      type="radio"
                      name="timeOption"
                      value="custom"
                      checked={timeOption === 'custom'}
                      onChange={() => setTimeOption('custom')}
                      className="text-brand-500 focus:ring-brand-500 bg-surface-900 border-white/10"
                    />
                    Custom Time
                  </label>
                </div>
              </div>

              {timeOption === 'half_day' && (
                <div className="animate-in fade-in duration-200">
                  <label className="label">Select Session</label>
                  <select
                    value={halfDaySession}
                    onChange={(e) => setHalfDaySession(e.target.value)}
                    className="input-field text-white"
                  >
                    <option value="Morning Session (FN)">Morning Session (FN)</option>
                    <option value="Afternoon Session (AN)">Afternoon Session (AN)</option>
                  </select>
                </div>
              )}

              {timeOption === 'custom' && (
                <div className="grid grid-cols-2 gap-4 animate-in fade-in duration-200">
                  <div>
                    <label className="label">Start Time</label>
                    <input
                      type="time"
                      value={timeStart}
                      onChange={(e) => setTimeStart(e.target.value)}
                      className="input-field text-white animate-in fade-in duration-200"
                      required={timeOption === 'custom'}
                    />
                  </div>
                  <div>
                    <label className="label">End Time</label>
                    <input
                      type="time"
                      value={timeEnd}
                      onChange={(e) => setTimeEnd(e.target.value)}
                      className="input-field text-white animate-in fade-in duration-200"
                      required={timeOption === 'custom'}
                    />
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Team OD Selection */}
          <div className="p-5 rounded-xl bg-white/5 border border-white/10 space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-white">Apply as a Team?</p>
                <p className="text-xs text-slate-500">Toggle if you are representing a team for this event</p>
              </div>
              <button
                type="button"
                onClick={() => {
                  setIsTeam(!isTeam)
                  if (!isTeam && teamMembers.length === 0) {
                    setTeamMembers([{ name: '', rollNumber: '' }])
                  }
                }}
                className={clsx(
                  'relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none',
                  isTeam ? 'bg-brand-600' : 'bg-white/10'
                )}
              >
                <span
                  className={clsx(
                    'pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out',
                    isTeam ? 'translate-x-5' : 'translate-x-0'
                  )}
                />
              </button>
            </div>

            {isTeam && (
              <div className="space-y-3 pt-2 border-t border-white/10 animate-in fade-in duration-200">
                <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Team Member Details</p>
                
                {teamMembers.map((member, index) => (
                  <div key={index} className="flex gap-3 items-end bg-white/5 p-3 rounded-xl border border-white/5">
                    <div className="flex-1">
                      <label className="label text-xs">Student Name</label>
                      <input
                        type="text"
                        className="input-field text-sm py-2"
                        placeholder="e.g. John Doe"
                        value={member.name}
                        onChange={(e) => handleTeamMemberChange(index, 'name', e.target.value)}
                        required={isTeam}
                      />
                    </div>
                    <div className="flex-1">
                      <label className="label text-xs">Roll Number</label>
                      <input
                        type="text"
                        className="input-field text-sm py-2"
                        placeholder="e.g. 21CS001"
                        value={member.rollNumber}
                        onChange={(e) => handleTeamMemberChange(index, 'rollNumber', e.target.value)}
                        required={isTeam}
                      />
                    </div>
                    {teamMembers.length > 1 && (
                      <button
                        type="button"
                        onClick={() => removeTeamMember(index)}
                        className="p-2.5 rounded-xl bg-danger-600/20 text-danger-400 border border-danger-600/20 hover:bg-danger-600 hover:text-white transition-all duration-200"
                      >
                        <X className="w-4 h-4" />
                      </button>
                    )}
                  </div>
                ))}

                <button
                  type="button"
                  onClick={addTeamMember}
                  className="btn-ghost w-full py-2 text-xs flex items-center justify-center gap-1"
                >
                  + Add Member
                </button>
              </div>
            )}
          </div>

          {/* Dropzone */}
          <div>
            <label className="label">Proof Document</label>
            <div {...getRootProps()} className={clsx(
              'border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200',
              isDragActive ? 'border-brand-500 bg-brand-600/10' : 'border-white/10 hover:border-white/20 hover:bg-white/5',
              file && 'border-accent-500/50 bg-accent-600/5'
            )}>
              <input {...getInputProps()} />
              {file ? (
                <div className="flex items-center justify-center gap-3">
                  <FileText className="w-8 h-8 text-accent-400" />
                  <div className="text-left">
                    <p className="text-sm font-semibold text-white">{file.name}</p>
                    <p className="text-xs text-slate-500">{(file.size / 1024).toFixed(1)} KB</p>
                  </div>
                  <button type="button" onClick={(e) => { e.stopPropagation(); setFile(null) }}
                    className="ml-2 p-1 rounded-lg hover:bg-white/10 text-slate-500 hover:text-white">
                    <X className="w-4 h-4" />
                  </button>
                </div>
              ) : (
                <div>
                  <Upload className="w-8 h-8 text-slate-600 mx-auto mb-3" />
                  <p className="text-sm text-slate-400">
                    {isDragActive ? 'Drop it here!' : 'Drag & drop or click to upload'}
                  </p>
                  <p className="text-xs text-slate-600 mt-1">PDF, PNG, JPG, WEBP · Max 10 MB</p>
                </div>
              )}
            </div>
          </div>
        </div>

        <button type="submit" disabled={submitting || !file || !eventName} className="btn-primary w-full flex items-center justify-center gap-2">
          {submitting ? (
            <><Loader className="w-4 h-4 animate-spin" /> Processing…</>
          ) : (
            <><Upload className="w-4 h-4" /> Submit for Verification</>
          )}
        </button>
      </form>
    </div>
  )
}
