import { useEffect, useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { api } from '../api'
import { EntryModal, Icon, Panel } from '../ui'

const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`
const CHECKS = [
  ['name', 'Name and employee number of one person'],
  ['transaction_ids', '1 to 100 ledger entries that are part of the scheme'],
  ['document', '1 to 20 documents, every one received from the client'],
  ['reasoning', 'Reasoning of 50 to 4000 characters for the judges'],
]

function Check({ ok, text }) {
  return (
    <li>
      <motion.span key={String(ok)} initial={{ scale: 0.4, opacity: 0 }} animate={{ scale: 1, opacity: 1 }}
        style={{ width: 22, height: 22, borderRadius: 999, display: 'grid', placeItems: 'center', background: ok ? 'var(--green-tint)' : 'var(--red-tint)', color: ok ? 'var(--green-text)' : 'var(--red-text)' }}>
        <Icon name={ok ? 'check' : 'x'} size={13} stroke={2.4} />
      </motion.span>
      <span>{text}</span>
    </li>
  )
}

export default function Accuse({ data, ds, refresh }) {
  const [sel, setSel] = useState(data.drafts[0]?.file)
  const draft = data.drafts.find((d) => d.file === sel)
  const [reasoning, setReasoning] = useState(draft?.accusation.reasoning || '')
  const [errors, setErrors] = useState(null)
  const [confirm, setConfirm] = useState(false)
  const [rid, setRid] = useState('')
  const [code, setCode] = useState('')
  const [busy, setBusy] = useState('')
  const [result, setResult] = useState(null)
  const filed = new Set(data.filed.map((f) => f.name))
  const [entry, setEntry] = useState(null)
  const standing = draft && data.filed.find((f) => f.name === draft.accusation.name)
  const withdraw = async () => {
    if (!standing || !window.confirm(`Withdraw the accusation against ${standing.name}? It stops counting for or against the team.`)) return
    setBusy('withdraw'); try { setResult({ withdrawn: await api.withdraw(ds, standing.id) }); refresh() } catch (e) { setResult({ error: e.message }) } setBusy('')
  }
  const accusation = useMemo(() => draft && { ...draft.accusation, reasoning }, [draft, reasoning])

  useEffect(() => { setReasoning(draft?.accusation.reasoning || ''); setConfirm(false); setRid(''); setCode(''); setResult(null) }, [sel]) // eslint-disable-line
  useEffect(() => {
    if (!accusation) return
    const t = setTimeout(() => api.validate(ds, accusation).then((r) => setErrors(r.errors)).catch((e) => setErrors([e.message])), 350)
    return () => clearTimeout(t)
  }, [accusation, ds])

  const okFor = (key) => errors && !errors.some((e) => e.includes(key))
  const final = ds === 'final'
  const already = draft && filed.has(draft.accusation.name)  // never file the same person twice by accident
  const canFile = !already && errors && errors.length === 0 && (!final || (confirm && (!data.twofa || (rid && code.length >= 4))))
  const sendCode = async () => { setBusy('code'); try { setRid((await api.start2fa()).request_id) } catch (e) { setResult({ error: e.message }) } setBusy('') }
  const file = async () => {
    setBusy('file')
    try { setResult(await api.accuse(ds, { accusation, confirm, request_id: rid, code })); refresh() } catch (e) { setResult({ error: e.message }) }
    setBusy('')
  }

  return (
    <div className="grid acc">
      <EntryModal ds={ds} id={entry} onClose={() => setEntry(null)} />
      <Panel title="Drafts" explain="Gemini's review writes a draft only for accuse-ready cases. Nothing is filed until a person reads the case and presses File accusation. On the final, a wrong accusation counts against the team and stands until withdrawn.">
        {!data.drafts.length && <div className="empty">No drafts yet. Run the Gemini review on the Pipeline page.</div>}
        <div className="people">
          {data.drafts.map((d) => (
            <button key={d.file} className="person" aria-pressed={sel === d.file} onClick={() => setSel(d.file)}>
              <span style={{ fontWeight: 600 }}>{d.accusation.name}</span>
              {filed.has(d.accusation.name) ? <span className="pill green"><span aria-hidden="true">✓</span>Filed</span> : <span className="pill ghost">Draft</span>}
              <span className="muted" style={{ fontSize: 13 }}>{plural(d.accusation.transaction_ids.length, 'entry', 'entries')}, {plural(d.accusation.document_ids.length, 'document', 'documents')}</span>
              {data.review[d.accusation.name]?.summary && <span className="draft-summary">{data.review[d.accusation.name].summary}</span>}
            </button>
          ))}
        </div>
      </Panel>

      {draft && (
        <div className="grid">
          <Panel title={`Accuse ${draft.accusation.name}`} explain="The accusation names the person, the ledger entries that are part of what they did, the documents that prove it, and reasoning the judges read. The checklist is the same validation the server runs before sending.">
            <div className="grid" style={{ gap: 14 }}>
              {data.review[draft.accusation.name]?.summary && <p className="summary"><b>In short:</b> {data.review[draft.accusation.name].summary}</p>}
              <div className="muted">Employee number <span className="mono" style={{ color: 'var(--ink)' }}>{draft.accusation.employee_id}</span></div>
              <div>{draft.accusation.transaction_ids.slice(0, 24).map((e) => <button key={e} className="chip mono link-chip" onClick={() => setEntry(e)} title="Open the ledger entry and its documents">{e}</button>)}
                {draft.accusation.transaction_ids.length > 24 && <span className="chip">+{draft.accusation.transaction_ids.length - 24} more</span>}</div>
              <label htmlFor="reason" style={{ fontWeight: 600 }}>Reasoning</label>
              <textarea id="reason" className="reason" value={reasoning} onChange={(e) => setReasoning(e.target.value)} />
              <div className="muted" style={{ fontSize: 13 }}>{reasoning.length} of 4000 characters</div>
              <ul className="checks">{CHECKS.map(([k, t]) => <Check key={k} ok={okFor(k)} text={t} />)}</ul>
              {errors?.length > 0 && <p className="err">{errors.join('; ')}</p>}
            </div>
          </Panel>

          <Panel title={final ? 'File on the final' : 'File on practice'} explain={final
            ? 'Two locks before a final accusation leaves this laptop: you confirm you read the documents and look-alike checks, and a one-time code goes to the lead auditor\'s phone (Vonage Verify).'
            : 'Practice tells us at once whether the accusation is right. Wrong practice accusations are still counted, so file only cases that pass the full standard.'}>
            <div className="grid" style={{ gap: 12 }}>
              {final && (
                <label style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
                  <input type="checkbox" checked={confirm} onChange={(e) => setConfirm(e.target.checked)} style={{ marginTop: 4 }} />
                  <span>I have read the cited documents and the look-alike checks for {draft.accusation.name}.</span>
                </label>
              )}
              {final && data.twofa && (
                <div style={{ display: 'flex', gap: 10, alignItems: 'center', flexWrap: 'wrap' }}>
                  <button className="btn light" onClick={sendCode} disabled={busy === 'code' || !confirm}><Icon name="shield" size={16} />{rid ? 'Send a new code' : 'Send code to the lead auditor'}</button>
                  <AnimatePresence>{rid && (
                    <motion.input initial={{ opacity: 0, x: -8 }} animate={{ opacity: 1, x: 0 }} className="code-input" inputMode="numeric" autoComplete="one-time-code"
                      placeholder="code" value={code} onChange={(e) => setCode(e.target.value.replace(/\D/g, ''))} aria-label="Verification code" />
                  )}</AnimatePresence>
                </div>
              )}
              {final && !data.twofa && <p className="muted" style={{ margin: 0 }}>Vonage is not configured, so the confirmation box is the only lock.</p>}
              <div><button className={`btn ${final ? 'danger' : 'primary'}`} disabled={!canFile || busy === 'file'} onClick={file}>
                {busy === 'file' ? 'Filing…' : already ? 'Already filed' : 'File accusation'}</button>
                {final && standing && <button className="btn light" onClick={withdraw} disabled={busy === 'withdraw'}>{busy === 'withdraw' ? 'Withdrawing…' : 'Withdraw accusation'}</button>}</div>
              <AnimatePresence>{result && (
                <motion.div initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} className={result.error ? 'err' : 'tile'} role="status">
                  {result.error ? result.error : result.withdrawn ? 'Withdrawn: it no longer stands.' : result.correct === true ? `Filed. Cortea says this accusation is correct.`
                    : result.correct === false ? 'Filed. Cortea says this accusation is wrong, and it is counted. Check which rule produced it before filing another.' : `Filed. Accusation ${result.accusation_id || ''} stands until withdrawn.`}
                </motion.div>
              )}</AnimatePresence>
            </div>
          </Panel>
        </div>
      )}
    </div>
  )
}
