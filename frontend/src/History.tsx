import { useEffect, useState } from 'react'
import { api, send } from './api'

const KINDS = { illness: 'Past illness', allergy: 'Allergy', medicine: 'Medicine', family: 'Family history', symptom: 'Symptom', habit: 'Daily habit' }

export default function History() {
  const [list, setList] = useState<any[]>([])
  const [category, setCategory] = useState('symptom')
  const [text, setText] = useState('')
  const [editing, setEditing] = useState<number | null>(null)
  const [error, setError] = useState('')
  const load = () => api('/history').then(setList).catch((e) => setError(e.message))
  useEffect(() => { load() }, [])
  const done = () => { setText(''); setEditing(null); setError(''); load() }
  const save = () => api(editing ? `/history/${editing}` : '/history', send(editing ? 'PUT' : 'POST', { category, text }))
    .then(done).catch((e) => setError(e.message))
  const remove = (id: number) => api(`/history/${id}`, { method: 'DELETE' }).then(done).catch((e) => setError(e.message))
  return (
    <>
      <section className="card">
        <h3>{editing ? 'Update this entry' : 'Add to your history'}</h3>
        <select value={category} onChange={(e) => setCategory(e.target.value)}>
          {Object.entries(KINDS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
        <textarea value={text} maxLength={1000} placeholder="Write in your own words" onChange={(e) => setText(e.target.value)} />
        <button disabled={!text.trim()} onClick={save}>Save</button>
        {editing && <button onClick={done}>Cancel</button>}
        {error && <p className="warning">{error}</p>}
      </section>
      {list.map((h) => (
        <section className="card" key={h.id}>
          <h3>{KINDS[h.category as keyof typeof KINDS]} <span className="tag">entered by you</span></h3>
          <p>{h.text}</p>
          <button onClick={() => { setEditing(h.id); setCategory(h.category); setText(h.text) }}>Edit</button>
          <button onClick={() => remove(h.id)}>Delete</button>
        </section>
      ))}
    </>
  )
}
