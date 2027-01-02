import { useEffect, useState } from 'react'
import { api, niceDate, docName } from '../api'
import Card from '../components/common/Card'
import type { Doc, Event } from '../types'

type Change = Event & { name: string; confirmed: number; patient_reported: number }
const WORDS: Record<string, string> = { start: 'started', change: 'dose recorded', stop: 'stopped', short_course: 'short course' }
const assessment = (text: string) =>
  text.match(/(?:Assessment|Diagnosis|Impression)\s*\n([\s\S]{1,300}?)(?=\n(?:Medicine|Plan|Advice|Follow|Seen)|$)/)?.[1]

export default function Timeline() {
  const [docs, setDocs] = useState<Doc[]>([])
  const [changes, setChanges] = useState<Change[]>([])
  const [message, setMessage] = useState('')
  const [kind, setKind] = useState('')
  const [oldest, setOldest] = useState(false)
  const [search, setSearch] = useState('')
  const fail = (e: Error) => setMessage(e.message)
  const load = () => Promise.all([api<Doc[]>('/documents'), api<Change[]>('/medicines/events')])
    .then(([d, c]) => { setDocs([...d].reverse()); setChanges(c) }).catch(fail)
  useEffect(() => { load() }, [])

  async function upload(file?: File) {
    if (!file) return
    setMessage('Reading your report. This can take a minute…')
    const body = new FormData()
    body.append('file', file)
    try {
      const r = await api<{ status: string }>('/documents', { method: 'POST', body })
      setMessage(r.status === 'added' ? 'Report added. Check Medications for anything to confirm.' : 'This report was already added.')
      load()
    } catch (e) { fail(e as Error) }
  }
  const remove = (id: string) => window.confirm(`Delete the ${docName(id)}? This cannot be undone.`) &&
    api(`/documents/${encodeURIComponent(id)}`, { method: 'DELETE' }).then(load).catch(fail)
  const setDate = (id: string, date: string) => date &&
    api(`/documents/${encodeURIComponent(id)}/date?report_date=${date}`, { method: 'PUT' }).then(load).catch(fail)

  const matching = docs.filter((d) => d.id.includes(kind) && d.text.toLowerCase().includes(search.toLowerCase()))
  const shown = oldest ? [...matching].reverse() : matching
  const KINDS = [['All', ''], ['Lab reports', 'lab'], ['Prescriptions', 'prescription'], ['Visit notes', 'visit'], ['Hospital', 'discharge']]

  return (
    <div className="mx-auto max-w-4xl space-y-5">
      <Card title="Add a new report (typed PDF)">
        <input type="file" accept="application/pdf" onChange={(e) => upload(e.target.files?.[0])} />
        <p className="text-sm">{message}</p>
      </Card>
      <div className="flex flex-wrap items-center">
        {KINDS.map(([label, key]) => (
          <button key={label} className={`text-sm ${kind === key ? 'border-brand bg-brand text-white' : ''}`} onClick={() => setKind(key)}>{label}</button>
        ))}
        <select className="text-sm" value={oldest ? 'old' : 'new'} onChange={(e) => setOldest(e.target.value === 'old')}>
          <option value="new">Newest first</option><option value="old">Oldest first</option>
        </select>
        <input className="text-sm" placeholder="Search documents" value={search} onChange={(e) => setSearch(e.target.value)} />
      </div>
      {!shown.length && <p>No documents match.</p>}
      <ol className="space-y-4 border-l-2 border-slate-200 pl-5">
        {shown.map((d) => (
          <li key={d.id} className="relative">
            <span className="absolute -left-[27px] top-5 size-3 rounded-full bg-brand" />
            <Card>
              <div className="flex justify-between gap-3">
                <h2 className="font-semibold capitalize">{docName(d.id)}</h2>
                <span className="text-sm text-slate-500">{niceDate(d.date)}</span>
              </div>
              {!d.date && <p>Report date: <input type="date" onChange={(e) => setDate(d.id, e.target.value)} /></p>}
              {assessment(d.text) && <p className="mt-1 text-sm">{assessment(d.text)}</p>}
              <div className="my-2 flex flex-wrap gap-2">
                {changes.filter((c) => c.doc_id === d.id).map((c) => (
                  <span key={c.id} className="tag">{c.name}: {c.patient_reported ? 'as told by you' : WORDS[c.action]}{!c.confirmed && ' (to confirm)'}</span>
                ))}
              </div>
              <div className="flex items-center justify-between text-sm">
                <a className="font-medium text-brand hover:underline" href={`/api/documents/${encodeURIComponent(d.id)}/file`} target="_blank" rel="noreferrer">Open PDF</a>
                <button className="m-0 text-red-700" onClick={() => remove(d.id)}>Delete</button>
              </div>
            </Card>
          </li>
        ))}
      </ol>
    </div>
  )
}
