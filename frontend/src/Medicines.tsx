import { useEffect, useState } from 'react'
import { api, send, niceDate, docName } from './api'

export default function Medicines() {
  const [list, setList] = useState<any[]>([])
  const [name, setName] = useState('')
  const [mg, setMg] = useState('')
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState('')
  const load = () => api('/medicines').then(setList).catch((e) => setError(e.message))
  useEffect(() => { load() }, [])
  const check = () => api('/medicines/check', send('POST', { name, strength_mg: Number(mg) }))
    .then((r) => { setResult(r); setError('') }).catch((e) => setError(e.message))
  const confirm = (id: number) => api(`/medicines/events/${id}/confirm`, { method: 'POST' })
    .then(load).catch((e) => setError(e.message))
  const line = (label: string, e: any) => (
    <p key={label + e.id}>{label}: “{e.quote}” <small>({docName(e.doc_id)}, {niceDate(e.date)})</small></p>
  )
  return (
    <>
      <section className="card">
        <h3>Check a strip you have at home</h3>
        <input list="names" placeholder="Medicine name" value={name} onChange={(e) => { setName(e.target.value); setResult(null) }} />
        <datalist id="names">{list.map((m) => <option key={m.name} value={m.name} />)}</datalist>
        <input type="number" placeholder="Strength in mg" value={mg} onChange={(e) => { setMg(e.target.value); setResult(null) }} />
        <button disabled={!name.trim() || !(Number(mg) > 0)} onClick={check}>Check</button>
        {result && <p className={result.result === 'matches' ? 'good' : 'warning'}>{result.message}</p>}
      </section>
      {error && <p className="warning">{error}</p>}
      {list.map((m) => (
        <section className="card" key={m.name}>
          <h3>{m.name} <span className="tag">
            {!m.latest ? 'needs review' : m.latest.action === 'stop' ? 'stopped' : m.latest.action === 'short_course' ? 'short course' : 'current'}
          </span></h3>
          {m.latest && line('Latest record', m.latest)}
          {m.conflicts.map((e: any) => <div className="warning" key={e.id}>{line('Different, as told by you and not checked', e)}</div>)}
          {m.pending.map((e: any) => (
            <div className="warning" key={e.id}>{line('Read from a new report', e)}
              <button onClick={() => confirm(e.id)}>I checked it, confirm</button></div>
          ))}
        </section>
      ))}
    </>
  )
}
