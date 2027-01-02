import { useEffect, useState } from 'react'
import { api, niceDate } from '../api'
import Card from '../components/common/Card'
import type { DashboardData } from '../types'

type Entry = { id: number; category: string; text: string }

export default function Summary({ data }: { data: DashboardData }) {
  const [entries, setEntries] = useState<Entry[]>([])
  const [mine, setMine] = useState(false)
  const [note, setNote] = useState('')
  useEffect(() => { api<Entry[]>('/history').then(setEntries).catch(() => setNote('Your own notes could not be loaded.')) }, [])

  const assessed = [...data.documents].reverse()
    .map((d) => ({ date: d.date, text: d.text.match(/Assessment\s*\n([\s\S]*?)(?=\n(?:Medicine|Advice|Plan|Follow))/)?.[1] }))
    .find((a) => a.text)
  const current = data.medicines.filter((m) => m.latest && ['start', 'change'].includes(m.latest.action))
  const results = Object.entries(data.measurements).filter(([, r]) => r.length).map(([name, r]) => {
    const now = r.at(-1)!, before = r.at(-2)
    return `- ${name}: ${now.value} on ${niceDate(now.date)}${before ? ` (before: ${before.value} on ${niceDate(before.date)})` : ''}`
  })
  const text = [
    `Maya’s health summary, ${niceDate(data.today)}`,
    assessed && `Doctor’s latest assessment (${niceDate(assessed.date)}), in the doctor’s words:\n${assessed.text!.replace(/\s+/g, ' ')}`,
    `Latest results:\n${results.join('\n') || '- None found'}`,
    `Medicines in my records:\n${current.map((m) => `- ${m.name} ${m.strength_mg} mg`).join('\n') || '- None found'}`,
    ...data.medicines.filter((m) => m.conflicts.length || m.pending.length)
      .map((m) => `To check with the doctor: my records about ${m.name} do not all agree or are not confirmed.`),
    data.next_visit && `Next visit: ${niceDate(data.next_visit.date)}`,
    mine && entries.length > 0 && `Notes I wrote myself (not checked by a doctor):\n${entries.map((e) => `- ${e.category}: ${e.text}`).join('\n')}`,
    'Taken from my documents. It may be incomplete and is not medical advice.',
  ].filter(Boolean).join('\n\n')

  const copy = () => navigator.clipboard.writeText(text).then(() => setNote('Copied. Paste it into a message.'), () => setNote('Copy failed. Use Download.'))
  const download = () => {
    const link = document.createElement('a')
    link.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' }))
    link.download = 'maya-health-summary.txt'
    link.click()
    URL.revokeObjectURL(link.href)
  }
  return (
    <div className="mx-auto max-w-3xl">
      <Card title="Summary to share with family">
        <p className="mb-3 text-sm text-slate-500">Nothing is sent from this app. You choose what to share.</p>
        <label className="mb-3 flex gap-2 text-sm"><input type="checkbox" checked={mine} onChange={(e) => setMine(e.target.checked)} />Include notes I wrote myself</label>
        <pre className="mb-3 rounded-lg bg-slate-50 p-4">{text}</pre>
        <button className="bg-brand text-white" onClick={copy}>Copy</button>
        <button onClick={download}>Download</button>
        <p className="text-sm">{note}</p>
      </Card>
    </div>
  )
}
