import { useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { api } from '../api'
import { CountUp, EntryModal, Icon, JobLog, LevelPill, Modal, Panel, Skeleton, VerdictPill, money, useJob } from '../ui'

const FAMILY = [['PAY', 'P payroll ghosts'], ['WIR', 'W payees and approvals'], ['SUP', 'S supplier links'], ['AP', 'A purchase-to-pay'],
  ['EXP', 'E expenses'], ['SA', 'SA sales cut-off'], ['K', 'K stock counts'], ['C', 'C capitalisation'], ['AUTH', 'AUTH authority']]
const ORDER = { RED: 0, AMBER: 1, GREEN: 2 }
const top = (p) => p.findings.reduce((m, f) => Math.min(m, ORDER[f.level]), 2)

function Finding({ f, ds, standards, openDoc, openEntry }) {
  const [open, setOpen] = useState(false)
  const fam = FAMILY.find(([pre]) => f.rule.startsWith(pre))
  const std = fam && standards[fam[1]]
  return (
    <div className="finding">
      <button aria-expanded={open} onClick={() => setOpen(!open)}>
        <LevelPill level={f.level} />
        <span><b style={{ fontWeight: 600 }}>{f.rule}</b><div className="muted" style={{ fontSize: 13 }}>{f.fact.slice(0, 140)}</div></span>
        <motion.span animate={{ rotate: open ? 45 : 0 }} style={{ fontSize: 20, lineHeight: 1 }} aria-hidden="true">+</motion.span>
      </button>
      <AnimatePresence initial={false}>
        {open && (
          <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} style={{ overflow: 'hidden' }}>
            <div className="finding-body">
              <p style={{ marginTop: 0 }}>{f.fact}</p>
              <p className="muted" style={{ fontSize: 13 }}>Ledger reference: {/^GJ-/.test(f.entry) ? <button className="chip mono link-chip" onClick={() => openEntry(f.entry)}>{f.entry}</button> : <span className="mono">{f.entry}</span>}</p>
              <div>{f.documents.filter(Boolean).map((d) => (
                <button key={d} className="doc-btn" onClick={() => openDoc(d)}><Icon name="doc" size={14} /> <span className="mono">{d}</span></button>
              ))}</div>
              {std && (
                <div className="tile" style={{ marginTop: 10, fontSize: 13.5 }}>
                  <div style={{ fontWeight: 600, marginBottom: 4 }}>Why this rule exists</div>
                  <div className="muted">{std.answer.slice(0, 420)}</div>
                  <div style={{ marginTop: 6 }}>{std.sources.map((s) => (
                    <a key={s.url} href={s.url} target="_blank" rel="noreferrer" className="chip" style={{ textDecoration: 'none' }}>{s.title.slice(0, 48)}</a>
                  ))}</div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export default function Cases({ data, ds, refresh }) {
  const [q, setQ] = useState('')
  const people = useMemo(() => [...data.findings].sort((a, b) =>
    (data.review[b.person]?.ready ? 1 : 0) - (data.review[a.person]?.ready ? 1 : 0) || top(a) - top(b)), [data])
  const shown = people.filter((p) => `${p.person} ${p.title}`.toLowerCase().includes(q.toLowerCase()))
  const [sel, setSel] = useState(people[0]?.person)
  const p = people.find((x) => x.person === sel) || shown[0]
  const r = p && data.review[p.person]
  const [doc, setDoc] = useState(null)
  const [entry, setEntry] = useState(null)
  const { job, error, start, running } = useJob(() => refresh())
  const openDoc = async (id) => { setDoc({ id, loading: true }); setDoc(await api.doc(ds, id).catch((e) => ({ id, text: e.message }))) }

  if (!people.length) return <Panel title="Cases"><div className="empty">No findings yet. Request plan entries, then run the rules from the Pipeline page.</div></Panel>
  return (
    <div className="grid cases">
      <EntryModal ds={ds} id={entry} onClose={() => setEntry(null)} />
      <Panel title="People" explain="Everyone a rule found something about, accuse-ready cases first, then evidence (◆), leads (▲) and cleared look-alikes (✓). Shapes and words carry the status, not colour alone.">
        <input className="search" placeholder="Search a name or role" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search people" />
        <div className="people">
          {shown.map((x) => {
            const rv = data.review[x.person]
            return (
              <button key={x.person} className="person" aria-pressed={p?.person === x.person} onClick={() => setSel(x.person)}>
                <span style={{ fontWeight: 600 }}>{x.person}</span>
                {rv ? <VerdictPill review={rv} /> : <LevelPill level={['RED', 'AMBER', 'GREEN'][top(x)]} />}
                <span className="muted" style={{ fontSize: 13 }}>{x.title}</span>
                <span className="muted" style={{ fontSize: 13 }}>{rv?.value ? `$${money(rv.value)}` : `${x.findings.length} findings`}</span>
              </button>
            )
          })}
        </div>
      </Panel>

      {p && (
        <AnimatePresence mode="wait">
          <motion.div key={p.person} initial={{ opacity: 0, x: 12 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -12 }} className="grid">
            <section className="panel">
              <div style={{ display: 'flex', justifyContent: 'space-between', gap: 16, flexWrap: 'wrap' }}>
                <div>
                  <h2 className="case-title">{p.person}</h2>
                  <div className="muted" style={{ marginTop: 6 }}>{p.title}</div>
                  <div style={{ marginTop: 10, display: 'flex', gap: 8, flexWrap: 'wrap' }}><VerdictPill review={r} />
                    {r && <span className="pill ghost">decided by {r.model}</span>}
                    {r?.cost && <span className="pill ghost" title="Units: this case's own entries requested. Tokens and cost: model calls about this person.">{r.cost.units} units · {r.cost.tokens.toLocaleString()} tokens · ${r.cost.usd.toFixed(3)}</span>}</div>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <div className="muted">At stake</div>
                  <div style={{ fontSize: 48 }}><CountUp value={r?.value || 0} prefix="$" /></div>
                  <div className="muted" style={{ fontSize: 13 }}>{r?.value_basis || 'review the case to value it'}</div>
                </div>
              </div>
            </section>

            <Panel title="Gemini's check" explain="Gemini reads only the documents cited for this person, against the list of innocent look-alikes (declared interests, voided duplicates, delegations, rehires and more). It can hold a case back; it can never create an accusation. The verdict needs a RED rule, no innocent explanation, and at least two independent identifiers."
              actions={<button className="btn light" disabled={running} onClick={() => start(api.run(ds, 'review_person', { person: p.person }))}><Icon name="shield" size={16} />Review with Gemini</button>}>
              <JobLog job={job} error={error} />
              {r ? (
                <div className="grid" style={{ gap: 12, marginTop: job ? 12 : 0 }}>
                  <div>{r.identifiers.map((x) => <span className="chip" key={x}>{x}</span>)}</div>
                  {r.innocent_explanation_found && <p className="err">Innocent explanation: {r.innocent_explanation}</p>}
                  {!r.ready && r.missing && <p className="muted" style={{ margin: 0 }}>Missing: {r.missing}</p>}
                  {r.summary && <p className="summary"><b>In short:</b> {r.summary}</p>}
                  <details className="reasoning" open={!r.summary}><summary>Full reasoning for the judges</summary><blockquote>{r.reasoning}</blockquote></details>
                </div>
              ) : <div className="empty">Not reviewed yet. Gemini reviews RED cases automatically; leads can be reviewed on demand.</div>}
            </Panel>

            <Panel title="Findings and documents" explain="Each finding is one deterministic rule applied to documents we received. Open one to see the fact, the ledger entry, the documents behind it and the audit standard the rule comes from.">
              {[...p.findings].sort((a, b) => ORDER[a.level] - ORDER[b.level]).map((f, i) => (
                <Finding key={i} f={f} ds={ds} standards={data.standards} openDoc={openDoc} openEntry={setEntry} />
              ))}
            </Panel>
          </motion.div>
        </AnimatePresence>
      )}

      <Modal open={!!doc} title={doc ? `${doc.filename || doc.id}${doc.ocr ? ' (read from a scan by Gemini)' : ''}` : ''} onClose={() => setDoc(null)}>
        {doc?.loading ? <div style={{ padding: 22 }}><Skeleton height={240} /></div> : <pre>{doc?.text || 'This document has no text layer yet.'}</pre>}
      </Modal>
    </div>
  )
}
