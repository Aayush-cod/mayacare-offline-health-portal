import { useRef, useState, type Dispatch, type SetStateAction } from 'react'
import type { Turn } from '../types'
import { FileText, Info, Mic, Send, Square } from 'lucide-react'
import VoiceWave from '../components/common/VoiceWave'
import { api, send, niceDate, docName } from '../api'

const IDEAS = ['Is my sugar getting better?', 'Why was amlodipine stopped?', 'What dose of metformin is in my latest record?', 'Do my records mention allergies?']
export default function Assistant({ turns, setTurns }: { turns: Turn[]; setTurns: Dispatch<SetStateAction<Turn[]>> }) {
  const [text, setText] = useState('')
  const [busy, setBusy] = useState('')
  const [heard, setHeard] = useState('')
  const [recording, setRecording] = useState(false)
  const [stream, setStream] = useState<MediaStream | null>(null)
  const cancelled = useRef(false)
  const recorder = useRef<MediaRecorder | null>(null)

  async function ask(q: string) {
    if (!q.trim() || busy) return
    setBusy('Looking through your records…'); setText(''); setHeard('')
    const reply = await api<Omit<Turn, 'q'>>('/chat', send('POST', { question: q, previous: turns.at(-1)?.answer.slice(0, 6000) ?? '' }))
      .catch((e: Error) => ({ answer: e.message, sources: [], followup: false }))
    setTurns((old) => [...old, { q, ...reply, sources: reply.followup ? old.at(-1)?.sources ?? [] : reply.sources }]); setBusy('')
  }

  async function toggleMic() {
    if (recording) { recorder.current?.stop(); return }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const chunks: Blob[] = []
      cancelled.current = false
      setStream(stream)
      const r = new MediaRecorder(stream)
      r.ondataavailable = (e) => chunks.push(e.data)
      r.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop())
        setRecording(false); setStream(null)
        if (cancelled.current) return
        setBusy('Listening to your recording…')
        const body = new FormData()
        body.append('file', new Blob(chunks), 'voice.webm')
        try {
          const result = await api<{ transcript: string; english: string }>('/chat/voice', { method: 'POST', body })
          setHeard(result.transcript); setText(result.english)
        } catch (e) { setHeard((e as Error).message) }
        setBusy('')
      }
      recorder.current = r; r.start(); setRecording(true); setHeard('')
    } catch { setHeard('I could not use the microphone. Please allow it, or type your question.') }
  }

  return (
    <div className="mx-auto flex min-h-[70vh] max-w-3xl flex-col">
      <div className="flex-1 space-y-4">
        {turns.length === 0 && (
          <div className="rounded-xl border border-slate-200 bg-white p-6">
            <h2 className="font-semibold">Ask about your health records</h2>
            <p className="mb-3 text-sm text-slate-500">Answers come from your documents and what you have entered. This is not medical advice.</p>
            {IDEAS.map((i) => <button key={i} className="text-sm" onClick={() => ask(i)}>{i}</button>)}
          </div>
        )}
        {turns.map((t, n) => (
          <div key={n} className="space-y-3">
            <p className="question">{t.q}</p>
            <div className={`rounded-xl border p-4 ${t.sources.length ? 'border-slate-200 bg-white' : 'border-amber-200 bg-amber-50'}`}>
              {!t.sources.length && <Info size={18} className="mb-1 text-amber-700" />}
              <p className="answer">{t.answer}</p>
              {t.sources.length > 0 && (
                <div className="mt-3 flex flex-wrap items-center gap-2 border-t border-slate-100 pt-2 text-sm">
                  <span className="text-slate-500">From:</span>
                  {t.sources.map((s) => s.origin === 'document' ? (
                    <a key={s.label} className="rounded-full bg-teal-50 px-3 py-1 capitalize text-brand hover:underline"
                      href={`/api/documents/${encodeURIComponent(s.label)}/file`} target="_blank" rel="noreferrer">
                      <FileText size={14} className="mr-1 inline" />{docName(s.label)}, {niceDate(s.date)}
                    </a>
                  ) : <span key={s.label + s.date} className="rounded-full bg-slate-100 px-3 py-1">Your own entry ({s.label})</span>)}
                </div>
              )}
            </div>
          </div>
        ))}
        {busy && <p className="text-sm text-slate-500">{busy}</p>}
      </div>
      <div className="sticky bottom-0 bg-[#f7f9fa] pt-3">
        {heard && <p className="mb-2 text-sm text-slate-600">I heard: “{heard}”. Please check the question below, then send it.</p>}
        {stream && <VoiceWave stream={stream} onDone={() => recorder.current?.stop()}
          onCancel={() => { cancelled.current = true; recorder.current?.stop() }} />}
        <div className={stream ? 'hidden' : 'flex'}>
          <input className="min-w-0 flex-1" value={text} maxLength={500} placeholder="Type your question"
            onChange={(e) => setText(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && ask(text)} />
          <button aria-label={recording ? 'Stop recording' : 'Speak'} disabled={!!busy} onClick={toggleMic}
            className={recording ? 'text-red-600' : ''}>{recording ? <Square size={18} /> : <Mic size={18} />}</button>
          <button aria-label="Send" disabled={!!busy} onClick={() => ask(text)} className="mr-0 bg-brand text-white"><Send size={18} /></button>
        </div>
      </div>
    </div>
  )
}
