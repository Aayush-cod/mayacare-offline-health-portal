import { useState } from 'react'
import { api, send, niceDate, docName } from './api'

const IDEAS = ['Is my sugar getting better?', 'Why was amlodipine stopped?', 'What dose of metformin is in my latest record?']

export default function Ask() {
  const [question, setQuestion] = useState('')
  const [chat, setChat] = useState<any[]>([])
  const [busy, setBusy] = useState(false)
  async function ask(q: string) {
    if (!q.trim() || busy) return
    setBusy(true); setQuestion('')
    const reply = await api('/chat', send('POST', { question: q }))
      .catch((e) => ({ answer: e.message, sources: [] }))
    setChat((old) => [...old, { q, ...reply }]); setBusy(false)
  }
  return (
    <>
      <p>{IDEAS.map((i) => <button key={i} onClick={() => ask(i)}>{i}</button>)}</p>
      {chat.map((c, n) => (
        <div key={n}>
          <p className="question">{c.q}</p>
          <section className="card">
            <p className="answer">{c.answer.replaceAll('**', '')}</p>
            {c.sources.map((s: any) => (
              <details key={s.number}>
                <summary>[{s.number}] {s.origin === 'document' ? docName(s.label) : `You entered: ${s.label}`}, {niceDate(s.date)}</summary>
                <pre>{s.text}</pre>
              </details>
            ))}
          </section>
        </div>
      ))}
      {busy && <p>Looking through your records…</p>}
      <div className="askbar">
        <input value={question} maxLength={500} placeholder="Ask about your health records"
          onChange={(e) => setQuestion(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && ask(question)} />
        <button disabled={busy} onClick={() => ask(question)}>Ask</button>
      </div>
    </>
  )
}
