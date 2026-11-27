import clsx from 'clsx'

const STATUS_CONFIG = {
  submitted:        { label: 'Submitted',        color: 'bg-slate-500/20 text-slate-300 border-slate-500/30' },
  under_review:     { label: 'Under Review',     color: 'bg-brand-500/20 text-brand-300 border-brand-500/30' },
  pending_approval: { label: 'Pending Approval', color: 'bg-warn-500/20 text-warn-400 border-warn-500/30' },
  approved:         { label: 'Approved',         color: 'bg-accent-500/20 text-accent-400 border-accent-500/30' },
  rejected:         { label: 'Rejected',         color: 'bg-danger-500/20 text-danger-400 border-danger-500/30' },
  manual_review:    { label: 'Manual Review',    color: 'bg-purple-500/20 text-purple-400 border-purple-500/30' },
  verified:         { label: 'Verified',         color: 'bg-accent-500/20 text-accent-400 border-accent-500/30' },
  flagged:          { label: 'Flagged',          color: 'bg-warn-500/20 text-warn-400 border-warn-500/30' },
  pending:          { label: 'Pending',          color: 'bg-slate-500/20 text-slate-300 border-slate-500/30' },
}

export default function StatusBadge({ status, className }) {
  const cfg = STATUS_CONFIG[status] || { label: status, color: 'bg-slate-500/20 text-slate-300 border-slate-500/30' }
  return (
    <span className={clsx('badge border', cfg.color, className)}>
      <span className="w-1.5 h-1.5 rounded-full bg-current opacity-70" />
      {cfg.label}
    </span>
  )
}
