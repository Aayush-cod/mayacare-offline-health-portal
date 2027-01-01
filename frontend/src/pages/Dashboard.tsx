import { Activity, CalendarDays, ChevronRight, Droplet, HeartPulse, Scale } from 'lucide-react'
import { docName, niceDate } from '../api'
import Card from '../components/common/Card'
import HealthChart from '../components/dashboard/HealthChart'
import type { DashboardData, Page } from '../types'

const STATS = [['Latest HbA1c', 'HbA1c (%)', '%', Droplet], ['Blood pressure', 'Blood pressure (mmHg)', 'mmHg', HeartPulse],
  ['Current weight', 'Weight (kg)', 'kg', Scale], ['LDL cholesterol', 'LDL cholesterol (mg/dL)', 'mg/dL', Activity]] as const
const ACTIONS: [string, Page][] = [['Ask AI Health Assistant', 'AI Health Assistant'], ['View Medical History', 'Medical History'],
  ['Review Medications', 'Medications'], ['Prepare for Appointment', 'Appointments']]

export default function Dashboard({ data, go }: { data: DashboardData; go: (p: Page) => void }) {
  const current = data.medicines.filter((m) => m.latest && ['start', 'change'].includes(m.latest.action))
  const unsure = data.medicines.filter((m) => m.conflicts.length || m.pending.length)
  const visit = data.next_visit
  const ldlDoc = data.documents.find((d) => d.id === data.measurements['LDL cholesterol (mg/dL)']?.at(-1)?.doc_id)
  const aboveTarget = /LDL cholesterol is still above target/.test(ldlDoc?.text ?? '')
  return (
    <div className="space-y-5">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {STATS.map(([label, key, unit, Icon]) => {
          const r = data.measurements[key]?.at(-1)
          return (
            <Card key={key}>
              <div className="flex items-start justify-between">
                <p className="text-sm text-slate-500">{label}</p>
                <span className="rounded-lg bg-teal-50 p-2 text-brand"><Icon size={18} /></span>
              </div>
              <p className="text-2xl font-bold">{r?.value ?? '–'} <span className="text-sm font-normal text-slate-500">{unit}</span></p>
              {key.startsWith('LDL') && aboveTarget && <p className="text-xs font-medium text-amber-700">Above your documented target</p>}
              <p className="text-xs text-slate-500">{r ? niceDate(r.date) : 'Not found'}</p>
            </Card>
          )
        })}
      </div>
      {unsure.map((m) => (
        <p className="warning" key={m.name}><span className="capitalize">{m.name}</span>: your records do not all agree.{' '}
          <button className="m-0 py-1 text-sm" onClick={() => go('Medications')}>See why</button></p>
      ))}
      <div className="grid gap-5 xl:grid-cols-3">
        <div className="min-w-0 space-y-5 xl:col-span-2">
          <Card title="Upcoming appointment">
            <div className="flex flex-wrap items-center gap-4">
              <span className="rounded-lg bg-brand p-3 text-white"><CalendarDays /></span>
              <div className="flex-1">
                <p className="font-semibold">{visit ? niceDate(visit.date) : 'No visit found in your documents'}</p>
                {visit && <p className="text-sm text-slate-500">In {Math.round((Date.parse(visit.date) - Date.parse(data.today)) / 86400000)} days</p>}
              </div>
              <button className="m-0 text-sm" onClick={() => go('Appointments')}>Prepare</button>
            </div>
          </Card>
          <HealthChart measurements={data.measurements} />
          <Card title="Recent medical activity">
            <ul className="space-y-3">
              {data.documents.slice(-5).reverse().map((d) => (
                <li key={d.id} className="flex justify-between gap-3 border-l-2 border-teal-700 pl-3 text-sm">
                  <span className="capitalize">{docName(d.id)}</span><span className="text-slate-500">{niceDate(d.date)}</span>
                </li>
              ))}
            </ul>
          </Card>
        </div>
        <div className="space-y-5">
          <Card title="Quick actions">
            {ACTIONS.map(([label, page]) => (
              <button key={page} className="mr-0 flex w-full items-center justify-between text-sm" onClick={() => go(page)}>
                {label}<ChevronRight size={16} />
              </button>
            ))}
          </Card>
          <Card title="Current medications">
            {current.map((m) => (
              <div key={m.name} className="mb-3">
                <p className="font-medium"><span className="capitalize">{m.name}</span> {m.strength_mg} mg</p>
                <p className="text-xs text-slate-500">“{m.latest!.quote}” · {niceDate(m.latest!.date)}</p>
              </div>
            ))}
          </Card>
          <Card title="Allergies"><p>{data.allergies?.text ?? 'None found in your documents'}</p></Card>
        </div>
      </div>
    </div>
  )
}
