import { CalendarDays, ClipboardList, HeartPulse, LayoutDashboard, MessageCircle, Pill, Share2, UserPen } from 'lucide-react'
import type { Page } from '../../types'

const ITEMS = [['Dashboard', LayoutDashboard], ['AI Health Assistant', MessageCircle], ['Medical History', ClipboardList],
  ['Medications', Pill], ['Appointments', CalendarDays], ['My History', UserPen], ['Health Summary', Share2]] as const

export default function Sidebar({ page, open, go }: { page: Page; open: boolean; go: (p: Page) => void }) {
  return (
    <aside className={`fixed inset-y-0 left-0 z-30 flex w-64 flex-col border-r border-slate-200 bg-white p-4 transition-transform lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`}>
      <div className="mb-6 flex items-center gap-3">
        <span className="rounded-full bg-brand p-2 text-white"><HeartPulse size={20} /></span>
        <div><p className="font-bold leading-tight">MayaCare</p><p className="text-xs text-slate-500">Patient portal</p></div>
      </div>
      <nav className="flex flex-col gap-1">
        {ITEMS.map(([name, Icon]) => (
          <button key={name} onClick={() => go(name)}
            className={`m-0 flex items-center gap-3 border-0 text-left text-sm ${page === name ? 'bg-brand text-white' : 'text-slate-600 hover:bg-slate-100'}`}>
            <Icon size={18} />{name}
          </button>
        ))}
      </nav>
      <p className="mt-auto text-xs text-slate-500">Works offline. Your data stays on this laptop.</p>
    </aside>
  )
}
