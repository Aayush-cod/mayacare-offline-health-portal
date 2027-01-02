import { useState } from 'react'
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { niceDate } from '../../api'
import type { Reading } from '../../types'
import Card from '../common/Card'

const METRICS = ['HbA1c (%)', 'LDL cholesterol (mg/dL)', 'Weight (kg)']

export default function HealthChart({ measurements }: { measurements: Record<string, Reading[]> }) {
  const [metric, setMetric] = useState(METRICS[0])
  const points = (measurements[metric] ?? []).map((r) => ({ date: niceDate(r.date), value: Number(r.value) }))
  return (
    <Card title="Health metrics" action={
      <select className="m-0 py-1 text-sm" value={metric} onChange={(e) => setMetric(e.target.value)}>
        {METRICS.map((m) => <option key={m}>{m}</option>)}
      </select>}>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={points} margin={{ top: 10, right: 16, left: 8, bottom: 16 }}>
          <CartesianGrid stroke="#eef2f3" vertical={false} />
          <XAxis dataKey="date" fontSize={12} label={{ value: 'Date', position: 'insideBottom', offset: -12 }} />
          <YAxis domain={['auto', 'auto']} fontSize={12}
            label={{ value: metric.match(/\((.*)\)/)?.[1], angle: -90, position: 'insideLeft' }} />
          <Tooltip />
          <Line dataKey="value" name={metric} stroke="#1d4e57" strokeWidth={2.5} dot={{ r: 4 }} />
        </LineChart>
      </ResponsiveContainer>
    </Card>
  )
}
