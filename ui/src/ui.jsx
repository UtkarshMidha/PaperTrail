import { useEffect, useRef, useState } from 'react'
import { AnimatePresence, animate, motion, useReducedMotion } from 'framer-motion'
import { api } from './api'

const PATHS = {
  info: 'M12 11v6M12 7.5v.5',
  refresh: 'M20 11a8 8 0 1 0-2.3 5.6M20 5v6h-6',
  check: 'M5 12.5l4.2 4.2L19 7',
  x: 'M6 6l12 12M18 6L6 18',
  play: 'M8 5.5v13l11-6.5z',
  doc: 'M7 3h7l4 4v14H7zM14 3v4h4M9.5 12h5M9.5 16h5',
  shield: 'M12 3l7 3v5c0 4.5-3 8.2-7 10-4-1.8-7-5.5-7-10V6z',
  search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4',
  ext: 'M7 17L17 7M9 7h8v8',
}
export function Icon({ name, size = 18, stroke = 1.8 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={stroke}
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {name === 'info' && <circle cx="12" cy="12" r="9" />}
      <path d={PATHS[name]} />
    </svg>
  )
}

/** A panel with an optional plain-language explanation behind the (i) button. */
export function Panel({ title, explain, actions, className = '', children }) {
  const [open, setOpen] = useState(false)
  return (
    <section className={`panel ${className}`} aria-label={title}>
      <div className="panel-head">
        <h2>{title}</h2>
        <div className="panel-actions">
          {actions}
          {explain && (
            <button className="info-btn" aria-expanded={open} aria-label={`What is ${title}?`} onClick={() => setOpen(!open)}>
              <Icon name="info" size={16} />
            </button>
          )}
        </div>
      </div>
      <AnimatePresence initial={false}>
        {open && (
          <motion.p className="explain" initial={{ opacity: 0, y: -6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }}>
            {explain}
          </motion.p>
        )}
      </AnimatePresence>
      {children}
    </section>
  )
}

export function CountUp({ value = 0, decimals = 0, prefix = '', suffix = '' }) {
  const ref = useRef(null)
  const reduce = useReducedMotion()
  useEffect(() => {
    const fmt = (v) => `${prefix}${v.toLocaleString('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}${suffix}`
    if (reduce) { ref.current.textContent = fmt(value); return }
    const c = animate(0, value, { duration: 1.1, ease: [0.22, 1, 0.36, 1], onUpdate: (v) => { if (ref.current) ref.current.textContent = fmt(v) } })
    return () => c.stop()
  }, [value, decimals, prefix, suffix, reduce])
  return <span ref={ref} className="num">{prefix}0{suffix}</span>
}

/** Progress ring with a dotted outer track (fraction 0..1). */
export function Ring({ value = 0, size = 108, color = 'var(--green)', children, label }) {
  const sw = Math.max(3.5, size * 0.083), r = size / 2 - size * 0.13  // stroke and track scale with the ring
  const c = 2 * Math.PI * r
  const v = Math.max(0, Math.min(1, value || 0))
  return (
    <div style={{ position: 'relative', width: size, height: size, margin: '0 auto' }} role="img" aria-label={`${label}: ${Math.round(v * 100)}%`}>
      <svg width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={size / 2 - 2} fill="none" stroke="var(--hair)" strokeWidth={sw * 0.55} strokeDasharray="1 5" />
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--sunken)" strokeWidth={sw} />
        <motion.circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={color} strokeWidth={sw} strokeLinecap="round"
          transform={`rotate(-90 ${size / 2} ${size / 2})`} strokeDasharray={c}
          initial={{ strokeDashoffset: c }} animate={{ strokeDashoffset: c * (1 - v) }} transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1] }} />
      </svg>
      <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', fontWeight: 600 }}>{children}</div>
    </div>
  )
}

/** Single-series radar of where the leads sit; the list beside it carries the exact numbers. */
export function Radar({ axes, size = 250 }) {
  const [hover, setHover] = useState(null)
  const n = axes.length, cx = size / 2, cy = size / 2, R = size / 2 - 30
  const max = Math.max(1, ...axes.map((a) => a.value))
  const pt = (i, f) => [cx + R * f * Math.sin((2 * Math.PI * i) / n), cy - R * f * Math.cos((2 * Math.PI * i) / n)]
  const poly = axes.map((a, i) => pt(i, 0.08 + 0.92 * (a.value / max)).join(',')).join(' ')
  return (
    <div style={{ position: 'relative', width: size, margin: '0 auto' }}>
      <svg width={size} height={size} role="img" aria-label={`Leads by pattern: ${axes.map((a) => `${a.label} ${a.value}`).join(', ')}`}>
        {[0.25, 0.5, 0.75, 1].map((f) => (
          <polygon key={f} points={axes.map((_, i) => pt(i, f).join(',')).join(' ')} fill="none" stroke="var(--hair)" strokeWidth="1" />
        ))}
        {axes.map((_, i) => <line key={i} x1={cx} y1={cy} x2={pt(i, 1)[0]} y2={pt(i, 1)[1]} stroke="var(--hair)" />)}
        <motion.polygon points={poly} fill="rgba(19,138,82,.16)" stroke="var(--green)" strokeWidth="2" strokeLinejoin="round"
          initial={{ opacity: 0, scale: 0.6 }} animate={{ opacity: 1, scale: 1 }} style={{ transformOrigin: `${cx}px ${cy}px` }}
          transition={{ duration: 0.9, ease: [0.22, 1, 0.36, 1] }} />
        {axes.map((a, i) => {
          const [x, y] = pt(i, 0.08 + 0.92 * (a.value / max))
          const [lx, ly] = pt(i, 1.13)
          return (
            <g key={a.key} onMouseEnter={() => setHover(i)} onMouseLeave={() => setHover(null)}>
              <circle cx={x} cy={y} r="14" fill="transparent" />
              <circle cx={x} cy={y} r="4.5" fill="var(--green)" stroke="#fff" strokeWidth="2" />
              <text x={lx} y={ly} textAnchor="middle" dominantBaseline="middle" fontSize="12" fill="var(--muted)">{i + 1}</text>
            </g>
          )
        })}
      </svg>
      {hover !== null && (
        <div style={{ position: 'absolute', left: 8, top: 8, background: 'var(--ink)', color: '#fff', borderRadius: 10, padding: '6px 10px', fontSize: 12.5 }}>
          {axes[hover].label}: {axes[hover].value} planned requests
        </div>
      )}
    </div>
  )
}

const LEVEL = { RED: ['red', '◆', 'Evidence'], AMBER: ['amber', '▲', 'Lead'], GREEN: ['green', '✓', 'Cleared'] }
export function LevelPill({ level }) {
  const [tone, shape, word] = LEVEL[level] || ['ghost', '•', level]
  return <span className={`pill ${tone}`}><span aria-hidden="true">{shape}</span>{word}</span>
}
export function VerdictPill({ review }) {
  if (!review) return <span className="pill ghost">Not reviewed</span>
  return review.ready ? <span className="pill ink"><span aria-hidden="true">◆</span>Accuse-ready</span>
    : <span className="pill orange"><span aria-hidden="true">▲</span>Hold</span>
}

export function Skeleton({ height = 160, style }) {
  return <div className="skeleton" style={{ height, ...style }} aria-hidden="true" />
}

export function Modal({ open, title, onClose, children }) {
  const close = useRef(null)
  useEffect(() => {
    if (!open) return
    close.current?.focus()
    const esc = (e) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', esc)
    return () => window.removeEventListener('keydown', esc)
  }, [open, onClose])
  return (
    <AnimatePresence>
      {open && (
        <motion.div className="backdrop" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={onClose}>
          <motion.div className="modal" role="dialog" aria-modal="true" aria-label={title} onClick={(e) => e.stopPropagation()}
            initial={{ y: 24, scale: 0.98 }} animate={{ y: 0, scale: 1 }} exit={{ y: 16, opacity: 0 }} transition={{ type: 'spring', stiffness: 380, damping: 32 }}>
            <header><strong>{title}</strong><button ref={close} className="icon-btn" aria-label="Close" onClick={onClose}><Icon name="x" /></button></header>
            {children}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}

/** Starts a pipeline step on the server and streams its output until it finishes. */
export function useJob(onDone) {
  const [job, setJob] = useState(null)
  const [error, setError] = useState('')
  const timer = useRef(null)
  useEffect(() => () => clearInterval(timer.current), [])
  const start = async (promise) => {
    setError('')
    try {
      const j = await promise
      setJob(j)
      clearInterval(timer.current)
      timer.current = setInterval(async () => {
        const s = await api.job(j.id).catch(() => null)
        if (!s) return
        setJob(s)
        if (s.status !== 'running') { clearInterval(timer.current); onDone?.(s) }
      }, 700)
    } catch (e) { setError(e.message) }
  }
  return { job, error, start, running: job?.status === 'running' }
}

export function JobLog({ job, error }) {
  const box = useRef(null)
  useEffect(() => { if (box.current) box.current.scrollTop = box.current.scrollHeight }, [job?.lines?.length])
  if (error) return <p className="err" role="alert">{error}</p>
  if (!job) return null
  return (
    <div className="joblog" ref={box} aria-live="polite">
      <div className="state">
        {job.status === 'running' ? <span className="dots">{job.label}: working</span>
          : job.status === 'done' ? `${job.label}: finished` : `${job.label}: failed (exit ${job.code}). The last lines say why.`}
      </div>
      {job.lines.slice(-80).map((l, i) => (
        <motion.div key={Math.max(0, job.lines.length - 80) + i} className="line" initial={{ opacity: 0, x: -6 }} animate={{ opacity: 1, x: 0 }}>{l}</motion.div>
      ))}
    </div>
  )
}

export const money = (v) => v.toLocaleString('en-US', { maximumFractionDigits: 0 })
