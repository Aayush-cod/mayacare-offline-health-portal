import { useState } from 'react'
import Sidebar from './components/layout/Sidebar'
import Header from './components/layout/Header'
import Summary from './pages/Summary'
import Dashboard from './pages/Dashboard'
import Medications from './pages/Medications'
import Timeline from './pages/Timeline'
import Appointments from './pages/Appointments'
import Assistant from './pages/Assistant'
import History from './History'
import { useDashboard } from './hooks/useDashboard'
import type { Page, Turn } from './types'

export default function App() {
  const [page, setPage] = useState<Page>('Dashboard')
  const [menu, setMenu] = useState(false)
  const [turns, setTurns] = useState<Turn[]>([])
  const { data, error } = useDashboard(page)
  const go = (p: Page) => { setPage(p); setMenu(false); window.scrollTo(0, 0) }
  const alerts = data?.medicines.filter((m) => m.conflicts.length || m.pending.length).length ?? 0
  return (
    <div className="min-h-screen lg:pl-64">
      <Sidebar page={page} open={menu} go={go} />
      {menu && <div className="fixed inset-0 z-20 bg-black/30 lg:hidden" onClick={() => setMenu(false)} />}
      <Header page={page} alerts={alerts} go={go} onMenu={() => setMenu(true)} />
      <main className="p-4 lg:p-8">
        {page === 'Dashboard' && (data ? <Dashboard data={data} go={go} /> : <p>{error || 'Loading your records…'}</p>)}
        {page === 'AI Health Assistant' && <Assistant turns={turns} setTurns={setTurns} />}
        {page === 'Medical History' && <Timeline />}
        {page === 'Medications' && <Medications />}
        {page === 'Appointments' && (data ? <Appointments data={data} /> : <p>{error || 'Loading…'}</p>)}
        {page === 'Health Summary' && (data ? <Summary data={data} /> : <p>{error || 'Loading…'}</p>)}
        {page === 'My History' && <History />}
      </main>
    </div>
  )
}
