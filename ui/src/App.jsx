import { useCallback, useEffect, useState } from 'react'
import { AnimatePresence, LayoutGroup, motion } from 'framer-motion'
import { api } from './api'
import { Icon, Skeleton } from './ui'
import Overview from './pages/Overview'
import Plan from './pages/Plan'
import Cases from './pages/Cases'
import Accuse from './pages/Accuse'
import Pipeline from './pages/Pipeline'

const PAGES = { Overview, Plan, Cases, Accuse, Pipeline }

function Boot({ text = 'Opening the books: ledger screens, request plan and case files.' }) {
  return (
    <div className="boot">
      <div className="boot-inner">
        <div className="brand"><span className="brand-mark"><Logo /></span>PaperTrail</div>
        <p className="muted" style={{ marginTop: 18 }}>{text}</p>
        <div className="bar"><motion.div initial={{ width: '8%' }} animate={{ width: '92%' }} transition={{ duration: 2.4, ease: 'easeOut' }} /></div>
      </div>
    </div>
  )
}

const Logo = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">
    <path d="M6 3h9l3 3v15H6z" fill="#fff" />
    <path d="M9 13.5l2.2 2.2L15.5 11" stroke="#000" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
)

/** Sign-in: name + password, then the one-time code sent by SMS (Vonage Verify). */
function Login({ onDone, sms, password: needsPw }) {
  const [name, setName] = useState('')
  const [password, setPassword] = useState('')
  const [rid, setRid] = useState('')
  const [sent, setSent] = useState('')
  const [code, setCode] = useState('')
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  const submit = async (e) => {
    e.preventDefault(); setBusy(true); setErr('')
    try {
      if (!rid) {
        const r = await api.authStart(name, password)
        setPassword('')
        if (r.user) return onDone()
        setRid(r.request_id); setSent(r.sent_to)
      } else { await api.authCheck(rid, code); onDone() }
    } catch (x) { setErr(x.message) } finally { setBusy(false) }
  }
  return (
    <div className="boot">
      <motion.form className="login panel" onSubmit={submit} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
        <div className="brand"><span className="brand-mark"><Logo /></span>PaperTrail</div>
        <h1>Auditor sign-in</h1>
        <p className="muted">{!needsPw ? "Enter your name; a one-time code goes by SMS to the lead auditor's phone." : sms ? 'Your password, then a one-time code by SMS.' : 'Password only: the SMS step is switched off on this server.'}</p>
        {!rid ? (<>
          <label>Name<input autoComplete="username" value={name} onChange={(e) => setName(e.target.value)} required autoFocus /></label>
          {needsPw && <label>Password<input type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required /></label>}
          <button className="btn primary" disabled={busy}>{busy ? 'Sending' : needsPw ? 'Continue' : 'Send code'}</button>
        </>) : (<>
          <p className="muted" style={{ margin: 0 }}>Code sent: {sent}.</p>
          <label>Code<input className="code-input" inputMode="numeric" autoComplete="one-time-code" pattern="[0-9]{4,10}" value={code}
            onChange={(e) => setCode(e.target.value)} required autoFocus /></label>
          <div style={{ display: 'flex', gap: 8 }}>
            <button className="btn primary" disabled={busy}>{busy ? 'Verifying' : 'Sign in'}</button>
            <button type="button" className="btn light" onClick={() => { setRid(''); setCode('') }}>Start again</button>
          </div>
        </>)}
        {err && <p className="err" role="alert">{err}</p>}
      </motion.form>
    </div>
  )
}

function Workspace({ auth, onSignOut }) {
  const [ds, setDs] = useState(() => localStorage.getItem('pt-ds') || 'practice')
  const [page, setPageState] = useState(() => (PAGES[location.hash.slice(1)] ? location.hash.slice(1) : 'Overview'))
  const setPage = (p) => { setPageState(p); history.replaceState(null, '', `#${p}`) }  // each page has a link for the demo
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const refresh = useCallback(async (quiet = false) => {
    if (quiet !== true) setLoading(true)
    try { setData(await api.state(ds)); setError('') } catch (e) { setError(e.message) } finally { setLoading(false) }
  }, [ds])
  useEffect(() => { localStorage.setItem('pt-ds', ds); refresh() }, [ds, refresh])

  if (!data && loading) return <Boot />
  const Page = PAGES[page]
  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand"><span className="brand-mark"><Logo /></span>PaperTrail</div>
        <LayoutGroup>
          <nav className="nav" aria-label="Sections">
            {Object.keys(PAGES).map((p) => (
              <button key={p} aria-current={page === p ? 'page' : undefined} onClick={() => setPage(p)}>
                {page === p && <motion.div layoutId="pill" className="pill-bg" transition={{ type: 'spring', stiffness: 420, damping: 34 }} />}
                <span>{p}</span>
              </button>
            ))}
          </nav>
        </LayoutGroup>
        <div className="top-right">
          <div className="seg" role="group" aria-label="Dataset">
            {['practice', 'final'].map((d) => (
              <button key={d} aria-pressed={ds === d} onClick={() => setDs(d)}>{d === 'final' ? 'Final' : 'Practice'}</button>
            ))}
          </div>
          <button className="icon-btn" aria-label="Reload data" onClick={() => refresh()} disabled={loading}>
            <motion.span animate={{ rotate: loading ? 360 : 0 }} transition={loading ? { repeat: Infinity, duration: 0.9, ease: 'linear' } : { duration: 0 }} style={{ display: 'grid' }}>
              <Icon name="refresh" />
            </motion.span>
          </button>
          {auth.enabled ? (
            <div className="who">
              <span className="who-mark" aria-hidden="true"><Icon name="shield" size={15} /></span>
              <span><b>{auth.user}</b><span className="muted">{auth.sms ? 'signed in with SMS code' : 'password only'}</span></span>
              <button className="btn light sm" onClick={() => api.logout().finally(onSignOut)}>Sign out</button>
            </div>
          ) : <span className="pill orange" title="Add a reviewer: python server.py --add-reviewer &quot;Name&quot;">Sign-in off</span>}
        </div>
      </header>
      {error && <p className="err" role="alert">Could not load {ds}: {error}. Is <span className="mono">python server.py</span> running?</p>}
      {!data ? <Skeleton height={520} /> : (
        <AnimatePresence mode="wait">
          <motion.main key={page + ds} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }} transition={{ duration: 0.22 }}>
            <Page data={data} ds={ds} refresh={refresh} go={setPage} />
          </motion.main>
        </AnimatePresence>
      )}
    </div>
  )
}

export default function App() {
  const [auth, setAuth] = useState(null)
  const check = useCallback(() => api.authStatus().then(setAuth).catch(() => setAuth({ enabled: false, user: null, down: true })), [])
  useEffect(() => { check() }, [check])
  useEffect(() => {  // a session that expires mid-use sends the person back to sign-in
    const out = () => setAuth((a) => (a ? { ...a, user: null } : a))
    window.addEventListener('pt-signed-out', out)
    return () => window.removeEventListener('pt-signed-out', out)
  }, [])
  if (!auth) return <Boot text="Checking your session." />
  if (auth.enabled && !auth.user) return <Login sms={auth.sms} password={auth.password} onDone={check} />
  return <Workspace auth={auth} onSignOut={check} />
}
