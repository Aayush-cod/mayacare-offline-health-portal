import { useEffect, useState } from 'react'
import { api, niceDate, docName } from './api'

export default function Records() {
  const [docs, setDocs] = useState<any[]>([])
  const [message, setMessage] = useState('')
  const load = () => api('/documents').then(setDocs).catch((e) => setMessage(e.message))
  useEffect(() => { load() }, [])
  async function upload(file?: File) {
    if (!file) return
    setMessage('Reading your report. This can take a minute…')
    const body = new FormData()
    body.append('file', file)
    try {
      const r = await api('/documents', { method: 'POST', body })
      setMessage(r.status === 'added' ? 'Report added. Check My medicines for anything to confirm.' : 'This report was already added.')
      load()
    } catch (e) { setMessage((e as Error).message) }
  }
  const setDate = (id: string, date: string) => date &&
    api(`/documents/${encodeURIComponent(id)}/date?report_date=${date}`, { method: 'PUT' }).then(load).catch((e) => setMessage(e.message))
  return (
    <>
      <section className="card">
        <h3>Add a new report (typed PDF)</h3>
        <input type="file" accept="application/pdf" onChange={(e) => upload(e.target.files?.[0])} />
        <p>{message}</p>
      </section>
      {[...docs].reverse().map((d) => (
        <details className="card" key={d.id}>
          <summary><b>{docName(d.id)}</b> · {niceDate(d.date)}</summary>
          {!d.date && <p>Report date: <input type="date" onChange={(e) => setDate(d.id, e.target.value)} /></p>}
          <pre>{d.text}</pre>
        </details>
      ))}
    </>
  )
}
