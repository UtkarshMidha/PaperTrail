import { api } from '../api'
import { Icon, JobLog, Panel, useJob } from '../ui'

const STEPS = [
  ['Load the books', 'Ledger and company records are free downloads, loaded into ClickHouse once (python scripts/load_clickhouse.py).', ['0 units', '0 tokens', 'ClickHouse'], null],
  ['Screen the ledger', 'SQL over every journal line. Thresholds come from the company\'s own policies, authority matrix and data, never from practice values. Writes the ranked request plan.', ['0 units', '0 tokens', 'ClickHouse'], 'screens'],
  ['Request documents', 'One unit per ledger entry, cached for good. One entry returns its whole paper trail, so most leads settle with one or two units.', ['1 unit per entry', 'Cortea PBC'], 'plan'],
  ['Read the scans', 'Code reads HTML, CSV and text PDFs for free. Scanned receipts are read once by the cheapest Gemini model (it matched 89 of 89 practice scans).', ['0 units', 'Gemini Flash-Lite'], 'ocr'],
  ['Apply the rules', 'Deterministic rules turn documents into RED evidence, AMBER leads and GREEN look-alikes, per person.', ['0 units', '0 tokens'], 'rules'],
  ['Confirm the scans that matter', 'Only scans a RED finding depends on get an independent second read; 2 of 3 models must agree or the scan is withdrawn.', ['0 units', 'Gemini Flash, Pro on a tie'], 'confirm'],
  ['Gemini review', 'Gemini reads the cited documents of each RED case against the look-alike list. It can hold a case back, never accuse. Writes drafts and values each case.', ['0 units', 'Gemini Flash, Pro on conflict'], 'review'],
  ['Accuse', 'A person reads the draft and files it. On the final a code goes to the lead auditor\'s phone first.', ['free call', 'Vonage Verify'], 'accuse'],
]

function Step({ i, title, text, cost, step, ds, refresh, go }) {
  const { job, error, start, running } = useJob(() => refresh())
  const action = step === 'plan' ? <button className="btn light" onClick={() => go('Plan')}>Open the plan</button>
    : step === 'accuse' ? <button className="btn light" onClick={() => go('Accuse')}>Open the drafts</button>
    : step ? <button className="btn primary" disabled={running} onClick={() => start(api.run(ds, step))}><Icon name="play" size={14} />{running ? 'Running' : 'Run'}</button> : null
  return (
    <section className="panel step" aria-label={title}>
      <div className="step-no">{i + 1}</div>
      <div style={{ minWidth: 0 }}>
        <h2 style={{ margin: 0, fontSize: 17 }}>{title}</h2>
        <p className="muted" style={{ margin: '6px 0 0', fontSize: 14 }}>{text}</p>
        <div className="cost">{cost.map((c) => <span key={c} className="chip">{c}</span>)}</div>
        {action}
        <div style={{ marginTop: job || error ? 12 : 0 }}><JobLog job={job} error={error} /></div>
      </div>
    </section>
  )
}

export default function Pipeline({ data, ds, refresh, go }) {
  const { job, error, start, running } = useJob(() => refresh())
  const e = data.economics
  return (
    <div className="grid">
      <div className="grid steps">
        {STEPS.map(([t, x, c, s], i) => <Step key={t} i={i} title={t} text={x} cost={c} step={s} ds={ds} refresh={refresh} go={go} />)}
      </div>
      <Panel title="What each step cost" explain="Every model call and every document request is logged with its purpose. This is the economics Cortea scores: how much accuracy each unit and each token buys."
        actions={<button className="btn light" disabled={running} onClick={() => start(api.run(ds, 'standards'))}>Refresh audit standards (Tavily)</button>}>
        <JobLog job={job} error={error} />
        <div className="table-wrap">
          <table>
            <thead><tr><th>Step</th><th>Model</th><th>Calls</th><th>Tokens in</th><th>Tokens out</th><th>Cost</th></tr></thead>
            <tbody>
              {e.llm.map((r) => (
                <tr key={r.purpose + r.model}><td>{r.purpose}</td><td className="mono">{r.model}</td><td>{r.calls}</td>
                  <td>{r.tokens_in.toLocaleString()}</td><td>{r.tokens_out.toLocaleString()}</td><td>${r.usd.toFixed(4)}</td></tr>
              ))}
              {!e.llm.length && <tr><td colSpan="6" className="muted">No model calls yet on {ds}.</td></tr>}
            </tbody>
          </table>
        </div>
        <p className="muted" style={{ fontSize: 13 }}>Document requests logged: {data.counts.units_logged}
          {e.units_by_purpose.length > 0 && ` (${e.units_by_purpose.map((u) => `${u.purpose}: ${u.units}`).join(', ')})`}. Total model cost ${e.usd.toFixed(3)} for {e.tokens.toLocaleString()} tokens.</p>
      </Panel>
    </div>
  )
}
