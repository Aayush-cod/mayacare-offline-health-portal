import { Bell, Menu, Plus } from 'lucide-react'
import type { Page } from '../../types'

export default function Header({ page, alerts, go, onMenu }: { page: Page; alerts: number; go: (p: Page) => void; onMenu: () => void }) {
  return (
    <header className="sticky top-0 z-10 flex items-center gap-3 border-b border-slate-200 bg-white px-4 py-3 lg:px-8">
      <button className="m-0 p-2 lg:hidden" onClick={onMenu} aria-label="Open menu"><Menu size={20} /></button>
      <div className="min-w-0 flex-1">
        <h1 className="truncate text-lg font-semibold">{page}</h1>
        <p className="hidden text-sm text-slate-500 sm:block">Namaste, Maya. Here is your health overview.</p>
      </div>
      <button className="relative m-0 rounded-full p-2" onClick={() => go('Medications')} aria-label={`${alerts} items to check`}>
        <Bell size={18} />
        {alerts > 0 && <span className="absolute -right-1 -top-1 rounded-full bg-red-600 px-1.5 text-xs text-white">{alerts}</span>}
      </button>
      <button className="m-0 flex items-center gap-2 border-brand bg-brand text-sm text-white" onClick={() => go('Medical History')}>
        <Plus size={16} /><span className="hidden sm:inline">Add report</span>
      </button>
      <span className="grid size-9 place-items-center rounded-full bg-teal-100 font-semibold text-brand">M</span>
    </header>
  )
}
