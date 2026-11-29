import { useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import { api } from '../api'
import { CountUp, JobLog, Modal, Panel, Ring, useJob } from '../ui'

export const SCREEN = {
  S1: 'Paid twice under an altered invoice number', S1b: 'Small goods invoice still needed approval', S3: 'Recurring payee with one preparer',
  S4: 'Pay far above the job median', S5: 'Paid after the final pay', S6: 'Claims just under the approval line', S6c: 'Same amount claimed twice',
  S8: 'Paid within days despite its terms', S9: 'December sale credited in January', S9a: 'Billed before year end, shipped after',
  S11b: 'Approved without authority', S12: 'Stock count adjustment', S14: 'Split purchases under a limit', S15: 'Costs moved into fixed assets',
}

export default function Plan({ data, ds, refresh }) {
  const [prio, setPrio] = useState(0)
  const [ask, setAsk] = useState(false)
  const rows = useMemo(() => data.plan.filter((r) => !prio || r.priority === prio), [data.plan, prio])
  const todo = rows.filter((r) => !r.cached).map((r) => r.entry)
  const [n, setN] = useState(Math.min(10, todo.length))
  const { job, error, start, running } = useJob(() => refresh())
  const count = Math.min(n, todo.length)
  const p1 = data.plan.filter((r) => r.priority === 1)

  return (
    <div className="grid">
      <div className="grid kpis">
        {[['Entries in the plan', data.counts.plan, 'every one costs one unit, once'], ['Already received', data.counts.plan_cached, 'cached: free to read again'],
          ['Still to request', data.counts.plan - data.counts.plan_cached, 'in priority order'], ['Priority 1 cost', p1.length, 'units for the highest-yield leads']].map(([k, v, s]) => (
          <div className="panel kpi" key={k}><div className="muted">{k}</div><CountUp value={v} /><div className="muted" style={{ fontSize: 13, marginTop: 8 }}>{s}</div></div>
        ))}
      </div>

      <Panel title="Documents to request"
        explain="Each row is one ledger entry the free screens chose, ranked by how much a single unit is expected to settle. Requesting an entry returns its whole paper trail (order, invoice, receipt, payment, bank details, registry, change log), so one unit usually settles a lead. Rows already received cost nothing to read again."
        actions={
          <div className="seg" role="group" aria-label="Priority filter">
            {[0, 1, 2, 3, 4].map((p) => <button key={p} aria-pressed={prio === p} onClick={() => setPrio(p)}>{p ? `P${p}` : 'All'}</button>)}
          </div>
        }>
        <div style={{ display: 'flex', gap: 10, alignItems: 'center', flexWrap: 'wrap', marginBottom: 14 }}>
          <label htmlFor="n" className="muted">Request the next</label>
          <input id="n" type="number" min="0" max={todo.length} value={count} onChange={(e) => setN(Number(e.target.value))}
            style={{ width: 80, border: '1px solid var(--hair)', borderRadius: 12, padding: '8px 10px' }} />
          <span className="muted">of {todo.length} not yet received</span>
          <button className="btn primary" disabled={!count || running} onClick={() => setAsk(true)}>Request {count} documents</button>
        </div>
        <JobLog job={job} error={error} />
        <div className="table-wrap" style={{ marginTop: 12 }}>
          <table>
            <thead><tr><th>Priority</th><th>Lead</th><th>Entry</th><th>What the documents must show</th><th>Status</th></tr></thead>
            <tbody>
              {rows.map((r, i) => (
                <motion.tr key={r.entry} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: Math.min(i, 20) * 0.015 }}>
                  <td style={{ width: 70 }}><Ring value={(5 - r.priority) / 4} size={46} label={`Priority ${r.priority}`}>{r.priority}</Ring></td>
                  <td style={{ minWidth: 220 }}>
                    <div style={{ fontWeight: 600 }}>{r.subject}</div>
                    <div className="muted" style={{ fontSize: 13 }}>{SCREEN[r.screen] || r.screen}</div>
                    <div style={{ marginTop: 4 }}>{r.rules.split(' ').map((x) => <span className="chip" key={x}>{x}</span>)}</div>
                  </td>
                  <td className="mono">{r.entry}</td>
                  <td className="muted" style={{ fontSize: 13, maxWidth: 420 }}>{r.check.replaceAll('_', ' ')}</td>
                  <td>{r.cached ? <span className="pill green"><span aria-hidden="true">✓</span>Received</span> : <span className="pill ghost">To request</span>}</td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>

      <Modal open={ask} title={`Request ${count} documents`} onClose={() => setAsk(false)}>
        <div style={{ padding: 22 }}>
          <p style={{ marginTop: 0 }}>
            {ds === 'final'
              ? <>This spends <b>{count} metered units</b> on the final. Units count toward the team&apos;s score and cannot be refunded. Entries already received are skipped for free.</>
              : <>Practice units are not scored. {count} entries will be requested and read.</>}
          </p>
          <div className="mono" style={{ fontSize: 12.5, maxHeight: 140, overflow: 'auto', marginBottom: 16 }}>{todo.slice(0, count).join('  ')}</div>
          <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end' }}>
            <button className="btn light" onClick={() => setAsk(false)}>Cancel</button>
            <button className="btn primary" onClick={() => { setAsk(false); start(api.run(ds, 'pbc', { entries: todo.slice(0, count), confirm: true })) }}>
              Spend {count} units
            </button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
