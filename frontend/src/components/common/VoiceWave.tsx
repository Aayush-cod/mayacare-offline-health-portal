import { useEffect, useState } from 'react'
import { Check, X } from 'lucide-react'

export default function VoiceWave({ stream, onDone, onCancel }: { stream: MediaStream; onDone: () => void; onCancel: () => void }) {
  const [levels, setLevels] = useState<number[]>(Array(48).fill(0))
  useEffect(() => {
    const audio = new AudioContext()
    const analyser = audio.createAnalyser()
    audio.createMediaStreamSource(stream).connect(analyser)
    const samples = new Uint8Array(analyser.fftSize)
    const timer = setInterval(() => {
      analyser.getByteTimeDomainData(samples)
      const loudness = Math.sqrt(samples.reduce((sum, s) => sum + (s - 128) ** 2, 0) / samples.length)
      setLevels((old) => [...old.slice(1), Math.min(loudness / 40, 1)])
    }, 70)
    return () => { clearInterval(timer); audio.close() }
  }, [stream])
  return (
    <div className="flex items-center gap-2 rounded-full border border-slate-200 bg-white px-3 py-2">
      <button className="m-0 rounded-full p-2" aria-label="Cancel recording" onClick={onCancel}><X size={18} /></button>
      <div className="flex h-10 flex-1 items-center justify-end gap-[3px] overflow-hidden" aria-label="Recording">
        {levels.map((v, i) => <span key={i} className="w-[3px] shrink-0 rounded-full bg-brand" style={{ height: `${4 + v * 36}px` }} />)}
      </div>
      <button className="m-0 rounded-full bg-brand p-2 text-white" aria-label="Finish recording" onClick={onDone}><Check size={18} /></button>
    </div>
  )
}
