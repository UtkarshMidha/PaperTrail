import { useEffect, useState } from 'react'
import { api } from '../api'
import { Icon, JobLog, Panel, useJob } from '../ui'

const n = (v) => (v ?? 0).toLocaleString('en-US')

// [title, what it does, what it costs, step id (runs on the server) or page to open, what it has produced so far]
const STEPS = [
  ['Load the books', 'Ledger and company records are free downloads, loaded into ClickHouse once per dataset.', ['no units', 'no tokens', 'ClickHouse'], 'load',
    (d) => d.loaded ? `Loaded ${n(d.loaded.lines)} ledger lines (${n(d.loaded.entries)} entries, ${d.loaded.from} to ${d.loaded.to})${d.loaded.balanced === false ? '; NOT balanced' : ', balanced'}.` : 'Not loaded yet for this dataset.'],
  ['Screen the ledger', 'SQL over every journal line. Thresholds come from the company\'s own policies, authority matrix and data. Writes the ranked request plan.', ['no units', 'no tokens', 'ClickHouse'], 'screens',
    (d) => d.counts.plan ? `${n(d.counts.plan)} entries in the request plan.` : 'No plan yet.'],
  ['Request documents', 'One unit per ledger entry, cached for good. One entry returns its whole paper trail, so most leads settle with one or two units.', ['1 unit per entry', 'Cortea PBC'], 'plan',
    (d) => `${n(d.counts.plan_cached)} of ${n(d.counts.plan)} plan entries received; ${n(d.counts.cache)} entries in the cache.`],
  ['Read the scans', 'Code reads HTML, CSV and text PDFs for free. Scanned receipts are read once by the cheapest Gemini model.', ['no units', 'Gemini Flash-Lite'], 'ocr',
    (d) => d.gemini.scans_total ? `${n(d.gemini.scans_total)} scans read.` : 'No scans read yet.'],
  ['Apply the rules', 'Deterministic rules turn documents into RED evidence, AMBER leads and GREEN look-alikes, per person.', ['no units', 'no tokens'], 'rules',
    (d) => `${n(d.counts.people)} people with findings, ${n(d.counts.red)} with evidence.`],
  ['Round 2: follow-ups', 'For each person whose own act shows on a lead: one payslip (home, household, accounts). For a rep whose bonus rests on reversed sales: their credited invoices. Then the rules run again. Repeat until it requests nothing.', ['1 unit per entry', 'Cortea PBC'], 'followups',
    (d) => `${n(d.counts.cache - d.counts.plan_cached)} follow-up entries received so far.`],
  ['Confirm the scans that matter', 'Only scans a RED finding depends on get an independent second read; 2 of 3 models must agree or the scan is withdrawn.', ['no units', 'Gemini Flash, Pro on a tie'], 'confirm',
    (d) => `${n(d.gemini.scans_confirmed)} of ${n(d.gemini.scans_total)} scans confirmed by a second model (only scans a RED finding cites need it).`],
  ['Gemini review', 'Gemini reads the cited documents of each RED case against the look-alike list. It can hold a case back, never accuse. Writes drafts and values each case.', ['no units', 'Gemini Pro, two reads on the final'], 'review',
    (d) => `${n(d.counts.ready)} accuse-ready, ${n(d.counts.hold)} on hold, ${n(d.counts.cleared)} cleared.`],
  ['Accuse', 'A person reads the draft and files it. On the final a code goes to the lead auditor\'s phone first.', ['free call', 'Vonage Verify'], 'accuse',
    (d) => `${n(d.counts.filed)} filed.`],
]

// plain names for the purposes the run log records
const PURPOSE = {
  ocr: 'Read scanned receipts', 'ocr-confirm': 'Second read of a scan', 'ocr-tiebreak': 'Tie-break read of a scan',
  review: 'Case review (first model)', 'review-escalate': 'Case review: larger model on a conflict', 'review-confirm': 'Case review: second model before accusing',
  summary: 'One-line case summary', standards: 'Audit standards lookup',
}
const purpose = (p) => PURPOSE[p] || p.replace(/[-_]/g, ' ').replace(/^./, (c) => c.toUpperCase())

function Step({ i, title, text, cost, step, status, ds, refresh, go, initial }) {
  const { job, error, start, running } = useJob(() => refresh(), initial)
  const action = step === 'plan' ? <button className="btn light" onClick={() => go('Plan')}>Open the plan</button>
    : step === 'accuse' ? <button className="btn light" onClick={() => go('Accuse')}>Open the drafts</button>
    : <button className="btn primary" disabled={running} onClick={() => {
        if (step === 'followups' && ds === 'final' && !window.confirm('Round 2 spends one metered unit per entry it requests. Continue?')) return
        start(api.run(ds, step, step === 'followups' ? { confirm: true } : {}))
      }}><Icon name="play" size={14} />{running ? 'Running' : 'Run'}</button>
  return (
    <section className={`panel step ${running ? 'is-running' : ''}`} aria-label={title}>
      <div className="step-no">{i + 1}</div>
      <div style={{ minWidth: 0 }}>
        <h2>{title}</h2>
        <p className="muted step-text">{text}</p>
        <p className="step-status">{status}</p>
        <div className="cost"><span className="muted">Cost:</span>{cost.map((c) => <span key={c} className="chip">{c}</span>)}</div>
        {action}
        {(job || error) && <div style={{ marginTop: 12 }}><JobLog key={job?.id} job={job} error={error} /></div>}
      </div>
    </section>
  )
}

export default function Pipeline({ data, ds, refresh, go }) {
  const [jobs, setJobs] = useState({})
  useEffect(() => { api.jobs(ds).then(setJobs).catch(() => setJobs({})) }, [ds])  // runs survive tab switches and reloads
  useEffect(() => {  // while anything runs, keep the numbers above live
    const t = setInterval(async () => {
      const j = await api.jobs(ds).catch(() => null)
      if (j && Object.values(j).some((x) => x.status === 'running')) refresh(true)
    }, 4000)
    return () => clearInterval(t)
  }, [ds, refresh])
  const std = useJob(() => refresh(), jobs.standards)
  const e = data.economics
  return (
    <div className="grid">
      <div className="grid steps">
        {STEPS.map(([t, x, c, s, f], i) => <Step key={t} i={i} title={t} text={x} cost={c} step={s} status={f(data)} ds={ds} refresh={refresh} go={go} initial={jobs[s] || null} />)}
      </div>
      <Panel title="What each step cost" explain="Every model call and every document request is logged with its purpose. This is the economics Cortea scores: how much accuracy each unit and each token buys."
        actions={<button className="btn light" disabled={std.running} onClick={() => std.start(api.run(ds, 'standards'))}>Refresh audit standards (Tavily)</button>}>
        <JobLog key={std.job?.id} job={std.job} error={std.error} />
        <div className="table-wrap">
          <table>
            <thead><tr><th>Step</th><th>Model</th><th>Calls</th><th>Tokens in</th><th>Tokens out</th><th>Cost</th></tr></thead>
            <tbody>
              {e.llm.map((r) => (
                <tr key={r.purpose + r.model}><td>{purpose(r.purpose)}</td><td className="mono">{r.model}</td><td>{n(r.calls)}</td>
                  <td>{n(r.tokens_in)}</td><td>{n(r.tokens_out)}</td><td>${r.usd.toFixed(4)}</td></tr>
              ))}
              {!e.llm.length && <tr><td colSpan="6" className="muted">No model calls yet on {ds}.</td></tr>}
            </tbody>
            {e.llm.length > 0 && (
              <tfoot><tr><td>Total</td><td /><td>{n(e.llm.reduce((a, r) => a + r.calls, 0))}</td><td colSpan="2">{n(e.tokens)} tokens</td><td>${e.usd.toFixed(3)}</td></tr></tfoot>
            )}
          </table>
        </div>
      </Panel>
    </div>
  )
}
