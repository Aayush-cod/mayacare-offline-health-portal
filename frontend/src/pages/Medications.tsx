import { useEffect, useState } from 'react'
import { AlertTriangle, CheckCircle2, Pill, Search } from 'lucide-react'
import { api, send, niceDate, docName } from '../api'
import Card from '../components/common/Card'
import type { Event, Medicine } from '../types'

const group = (m: Medicine) => !m.latest ? 'Needs review'
  : m.latest.action === 'stop' ? 'Stopped' : m.latest.action === 'short_course' ? 'Short course' : 'Current'

function Record({ label, e }: { label: string; e: Event }) {
  return (
    <div className="text-sm">
      <p className="text-xs font-semibold uppercase text-slate-500">{label}</p>
      <p>“{e.quote}”</p>
      <p className="text-xs capitalize text-slate-500">{docName(e.doc_id)} · {niceDate(e.date)}</p>
    </div>
  )
}

export default function Medications() {
  const [list, setList] = useState<Medicine[]>([])
  const [name, setName] = useState('')
  const [mg, setMg] = useState('')
  const [result, setResult] = useState<{ result: string; message: string } | null>(null)
  const [error, setError] = useState('')
  const [purposes, setPurposes] = useState<Record<string, string>>({})
  const load = () => api<Medicine[]>('/medicines').then(setList).catch((e: Error) => setError(e.message))
  useEffect(() => { load(); api<Record<string, string>>('/medicines/purposes').then(setPurposes).catch(() => {}) }, [])
  const check = () => api<{ result: string; message: string }>('/medicines/check', send('POST', { name, strength_mg: Number(mg) }))
    .then((r) => { setResult(r); setError('') }).catch((e: Error) => setError(e.message))
  const confirm = (id: number) => api(`/medicines/events/${id}/confirm`, { method: 'POST' })
    .then(load).catch((e: Error) => setError(e.message))
  const ok = result?.result === 'matches'

  return (
    <div className="space-y-6">
      <Card title="Check a strip you have at home">
        <p className="mb-3 text-sm text-slate-500">Copy the name and strength printed on the strip.</p>
        <input list="names" placeholder="Medicine name" value={name} onChange={(e) => { setName(e.target.value); setResult(null) }} />
        <datalist id="names">{list.map((m) => <option key={m.name} value={m.name} />)}</datalist>
        <input type="number" placeholder="Strength in mg" value={mg} onChange={(e) => { setMg(e.target.value); setResult(null) }} />
        <button className="bg-brand text-white" disabled={!name.trim() || !(Number(mg) > 0)} onClick={check}>
          <Search size={16} className="mr-1 inline" />Check strip
        </button>
        {result && (
          <p className={`mt-2 flex gap-2 rounded-lg p-3 ${ok ? 'bg-green-50 text-green-900' : 'bg-amber-50 text-amber-900'}`}>
            {ok ? <CheckCircle2 /> : <AlertTriangle />}{result.message}
          </p>
        )}
      </Card>
      {error && <p className="warning">{error}</p>}
      {['Current', 'Needs review', 'Stopped', 'Short course'].map((title) => {
        const items = list.filter((m) => group(m) === title)
        return items.length > 0 && (
          <section key={title}>
            <h2 className="mb-3 font-semibold">{title}</h2>
            <div className="grid gap-4 xl:grid-cols-2">
              {items.map((m) => (
                <Card key={m.name}>
                  <div className="mb-3 flex items-center gap-3">
                    <span className="rounded-lg bg-teal-50 p-2 text-brand"><Pill size={18} /></span>
                    <p className="flex-1 font-semibold"><span className="capitalize">{m.name}</span> {title === 'Current' && `${m.strength_mg} mg`}</p>
                    <span className="tag">{title}</span>
                  </div>
                  <p className="mb-2 text-sm"><b>For:</b> {purposes[m.name] ?? 'Not stated in your documents'}</p>
                  {m.latest && <Record label="Latest record" e={m.latest} />}
                  {m.conflicts.length > 0 && (
                    <div className="warning">
                      <p className="mb-2 text-sm font-medium">Flagged because another report gives a different strength. Ask your doctor which is right.</p>
                      {m.conflicts.map((e) => <Record key={e.id} label="As told by you, not checked" e={e} />)}
                    </div>
                  )}
                  {m.pending.map((e) => (
                    <div className="warning" key={e.id}>
                      <Record label="Read from a new report" e={e} />
                      <button className="mt-2 text-sm" onClick={() => confirm(e.id)}>I checked the report, confirm</button>
                    </div>
                  ))}
                </Card>
              ))}
            </div>
          </section>
        )
      })}
    </div>
  )
}
