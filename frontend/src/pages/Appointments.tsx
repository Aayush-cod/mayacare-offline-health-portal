import { useEffect, useState } from 'react'
import { api, send, niceDate, docName } from '../api'
import Card from '../components/common/Card'
import type { DashboardData } from '../types'

type Visit = { date: string; doc_id: string; instructions: string; advice: string[] }

export default function Appointments({ data }: { data: DashboardData }) {
  const [own, setOwn] = useState<{ id: number; text: string }[]>([])
  const [text, setText] = useState('')
  const [error, setError] = useState('')
  const fail = (e: Error) => setError(e.message)
  const load = () => api<typeof own>('/questions').then(setOwn).catch(fail)
  useEffect(() => { load() }, [])
  const add = () => api('/questions', send('POST', { text })).then(() => { setText(''); load() }).catch(fail)
  const remove = (id: number) => api(`/questions/${id}`, { method: 'DELETE' }).then(load).catch(fail)
  const visit = data.next_visit as Visit | null
  const unsure = data.medicines.filter((m) => m.conflicts.length || m.pending.length)

  return (
    <div className="grid gap-5 xl:grid-cols-2">
      <div className="space-y-5">
        <Card title="Next appointment">
          {visit ? (
            <>
              <p className="text-2xl font-bold">{niceDate(visit.date)}</p>
              <p className="warning">{visit.instructions}</p>
              <p className="text-xs capitalize text-slate-500">From your {docName(visit.doc_id)}</p>
            </>
          ) : <p>No upcoming visit found in your documents.</p>}
        </Card>
        {!!visit?.advice.length && (
          <Card title="Before you go">
            {visit.advice.map((a) => <label key={a} className="mb-2 flex gap-2"><input type="checkbox" />{a}</label>)}
          </Card>
        )}
        <Card title="What changed recently">
          {Object.entries(data.measurements).map(([name, r]) => r.length > 1 && (
            <p key={name} className="flex justify-between text-sm">
              <span>{name}</span><span>{r.at(-2)!.value} → <b>{r.at(-1)!.value}</b></span>
            </p>
          ))}
        </Card>
      </div>
      <Card title="Questions for your doctor">
        <p className="text-xs font-semibold uppercase text-slate-500">Suggested from your records</p>
        <ul className="mb-4 list-disc pl-5">
          {unsure.map((m) => <li key={m.name}>My records give different strengths for {m.name}. Which is right?</li>)}
          <li>What do my latest results mean for me?</li>
          <li>Can you check all the medicines I bring with me?</li>
        </ul>
        <p className="text-xs font-semibold uppercase text-slate-500">Added by you</p>
        {own.map((q) => (
          <p key={q.id} className="flex items-center justify-between gap-2">{q.text}
            <button className="m-0 text-sm" onClick={() => remove(q.id)}>Remove</button></p>
        ))}
        <div className="mt-2 flex">
          <input className="min-w-0 flex-1" value={text} maxLength={300} placeholder="Write a question" onChange={(e) => setText(e.target.value)} />
          <button className="mr-0 bg-brand text-white" disabled={!text.trim()} onClick={add}>Add</button>
        </div>
        {error && <p className="warning">{error}</p>}
      </Card>
    </div>
  )
}
