import { motion } from 'framer-motion'
import { quick, CountUp, Panel, Radar, Ring, VerdictPill, money } from '../ui'

const SCHEME = [['PAY', 'Ghost employees'], ['SUP', 'Supplier payments'], ['WIR', 'Payee payments'], ['AP', 'Paid twice'], ['EXP', 'Expense claims'],
  ['SA', 'Year-end sales'], ['CAP', 'Capitalisation'], ['K', 'Stock counts']]
const scheme = (code) => (SCHEME.find(([p]) => code.startsWith(p)) || ['', code])[1]

function Chain({ c }) {
  const nodes = [
    ['Scheme', scheme(c.ruleCode), `rule ${c.ruleCode}`],
    ['Ledger entries', c.entries, 'cited in the accusation'],
    ['Documents', c.documents, 'each one received from the client'],
    ['At stake', `$${money(c.value)}`, c.basis],
  ]
  return (
    <div className="chain">
      <svg className="wire" preserveAspectRatio="none" viewBox="0 0 100 10" aria-hidden="true">
        <motion.path d="M2 5 H98" stroke="#000" strokeWidth="0.5" vectorEffect="non-scaling-stroke" strokeDasharray="4 3" fill="none"
          initial={{ pathLength: 0 }} animate={{ pathLength: 1 }} transition={{ duration: 1.1, ease: 'easeInOut' }} />
      </svg>
      {nodes.map(([k, v, sub], i) => (
        <motion.div key={k} className="node" initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.15 + i * 0.18, type: 'spring', stiffness: 260, damping: 24 }}>
          <span className="muted">{k}</span>
          <b className={String(v).length > 18 ? 'long' : undefined}>{v}</b>
          <span className="muted" style={{ fontSize: 12 }}>{sub}</span>
        </motion.div>
      ))}
    </div>
  )
}

export default function Overview({ data, go }) {
  const { counts, gemini, economics, patterns, review, findings } = data
  const ready = Object.values(review).filter((r) => r.ready).sort((a, b) => b.value - a.value)
  const lead = ready[0]
  const leadFindings = lead && findings.find((p) => p.person === lead.person)
  const topRed = leadFindings?.findings.find((f) => f.level === 'RED')
  const c = lead && {
    person: lead.person, title: lead.title, summary: quick(lead), value: lead.value, basis: lead.value_basis, entries: lead.entries.length,
    documents: lead.documents.length, rule: topRed?.rule || '', ruleCode: (topRed?.rule || '').split(' ')[0],
  }
  const cleared = counts.cleared
  const total = Math.max(1, counts.ready + counts.hold + cleared)
  const axes = patterns.map((p) => ({ key: p.key, label: p.label, value: p.plan || p.findings }))
  const pending1 = data.plan.filter((r) => r.priority === 1 && !r.cached).length
  const next = pending1 ? ['Request the priority-1 documents', `${pending1} entries, one unit each`, 'Plan', 'Open the plan']
    : counts.ready > counts.filed ? ['File the accuse-ready cases', `${counts.ready - counts.filed} waiting for a decision`, 'Accuse', 'Review drafts']
    : ['Look at the open leads', `${counts.hold} cases on hold`, 'Cases', 'Open cases']

  return (
    <div className="grid ov">
      <Panel className="cov" title="Where the leads are"
        explain="Free SQL screens over the whole ledger, grouped into the seven fraud patterns Cortea documents. Each point is how many documents the plan asks for in that pattern; nothing has been spent yet when a pattern is high here.">
        <Radar axes={axes} />
        <ol className="cov-list">
          {patterns.map((p, i) => (
            <li key={p.key}><span className="muted">{i + 1}</span><span>{p.label}</span>
              <span className={`pill ${p.findings ? 'red' : 'ghost'}`}>{p.plan} planned{p.findings ? `, ${p.findings} found` : ''}</span></li>
          ))}
        </ol>
      </Panel>

      <Panel className="hero" title="Strongest case"
        explain="The accuse-ready case with the most money at stake, traced from the person to the ledger entries and the documents that prove it. Accuse-ready means a deterministic rule found accusation-grade evidence, Gemini found no innocent explanation in the cited documents, and at least two independent facts tie the person to it."
        actions={lead && <VerdictPill review={lead} />}>
        <div className="hero-body">
          <div className="chain-stage">
            {c ? (<><h3>{c.person}</h3><p className="hero-sub">{c.title}{c.summary ? ` · ${c.summary}` : ''}</p><Chain c={c} /></>) : (
              <div className="empty">No accuse-ready case yet. Request the priority-1 documents, run the rules, then review the RED cases with Gemini.</div>
            )}
          </div>
          <div className="grid" style={{ gap: 12, alignContent: 'start' }}>
            <div className="stat">
              <div><div className="muted">Plan requested</div><span className={`pill ${counts.plan_cached ? 'green' : 'ghost'}`}>{counts.plan_cached} of {counts.plan}</span></div>
              <CountUp value={counts.plan ? (100 * counts.plan_cached) / counts.plan : 0} suffix="%" />
            </div>
            <div className="stat">
              <div><div className="muted">Model spend</div><span className="pill ghost">{economics.tokens.toLocaleString()} tokens</span></div>
              <CountUp value={economics.usd} decimals={2} prefix="$" />
            </div>
            <div className="stat">
              <div><div className="muted">People with evidence</div><span className="pill red"><span aria-hidden="true">◆</span>{counts.red} with evidence</span></div>
              <CountUp value={counts.red} />
            </div>
          </div>
        </div>
      </Panel>

      <Panel className="gem" title="Gemini at work"
        explain="Gemini reads only what code cannot: scanned receipts (cheapest model first, a second model only when a verdict depends on the scan) and the final check of each RED case for an innocent explanation. It can hold a case back; it can never accuse on its own.">
        <div className="rings">
          {[['Scans confirmed', gemini.scans_confirmed, gemini.scans_total],
            ['Reviews agreeing with the rules', gemini.reviews_agree, gemini.reviews_total],
            ['Calls on the small models', gemini.cheap_calls, gemini.calls]].map(([label, a, b]) => (
            <div key={label}>
              <Ring value={b ? a / b : 0} label={label}>{b ? `${Math.round((100 * a) / b)}%` : '–'}</Ring>
              <div style={{ marginTop: 8 }}>{label}</div>
              <div className="muted" style={{ fontSize: 12.5 }}>{a} of {b}</div>
            </div>
          ))}
        </div>
      </Panel>

      <Panel className="verd" title="Case verdicts"
        explain="Every person the rules found something about. Accuse-ready cases pass the full standard; on hold means something is missing or an innocent explanation may apply; cleared means only look-alike rules matched (declared interest, voided duplicate, and so on).">
        <div className="verd-bars">
          <div className="verd-head">
            {[['Accuse-ready', counts.ready], ['On hold', counts.hold], ['Cleared', cleared]].map(([k, v]) => (
              <div key={k}><div className="muted">{k}</div><CountUp value={v} /><div className="muted pct">{Math.round((100 * v) / total)}%</div></div>
            ))}
          </div>
          <div className="stack" role="img" aria-label={`Accuse-ready ${counts.ready}, on hold ${counts.hold}, cleared ${cleared}`}>
            {[[counts.ready, 'var(--ink)'], [counts.hold, 'var(--orange)'], [cleared, 'var(--hatch)']].map(([v, bg], i) => v > 0 && (
              <motion.div key={i} style={{ background: bg, flexGrow: v, transformOrigin: 'left' }} initial={{ scaleX: 0 }} animate={{ scaleX: 1 }}
                transition={{ delay: 0.2 + i * 0.12, duration: 0.7, ease: [0.22, 1, 0.36, 1] }} />
            ))}
          </div>
          <div className="muted" style={{ fontSize: 13 }}>{counts.filed} of {counts.ready} accuse-ready cases filed so far.</div>
        </div>
      </Panel>

      <div className="next next-card">
        <h3>{next[0]}</h3>
        <div>
          <div style={{ opacity: 0.85, marginBottom: 12 }}>{next[1]}</div>
          <button className="btn light" onClick={() => go(next[2])}>{next[3]}</button>
        </div>
      </div>
    </div>
  )
}
