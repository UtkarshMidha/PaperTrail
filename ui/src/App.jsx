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

function Boot() {
  return (
    <div className="boot">
      <div className="boot-inner">
        <div className="brand"><span className="brand-mark"><Logo /></span>PaperTrail</div>
        <p className="muted" style={{ marginTop: 18 }}>Opening the books: ledger screens, request plan and case files.</p>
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

export default function App() {
  const [ds, setDs] = useState(() => localStorage.getItem('pt-ds') || 'practice')
  const [page, setPageState] = useState(() => (PAGES[location.hash.slice(1)] ? location.hash.slice(1) : 'Overview'))
  const setPage = (p) => { setPageState(p); history.replaceState(null, '', `#${p}`) }  // each page has a link for the demo
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const refresh = useCallback(async () => {
    setLoading(true)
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
          <button className="icon-btn" aria-label="Reload data" onClick={refresh} disabled={loading}>
            <motion.span animate={{ rotate: loading ? 360 : 0 }} transition={loading ? { repeat: Infinity, duration: 0.9, ease: 'linear' } : { duration: 0 }} style={{ display: 'grid' }}>
              <Icon name="refresh" />
            </motion.span>
          </button>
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
