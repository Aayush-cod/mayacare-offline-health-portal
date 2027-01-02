export type Page = 'Dashboard' | 'AI Health Assistant' | 'Medical History' | 'Medications' | 'Appointments' | 'My History' | 'Health Summary'
export type Reading = { value: string; date: string; doc_id: string }
export type Event = { id: number; action: string; quote: string; date: string; doc_id: string }
export type Medicine = { name: string; strength_mg: number | null; latest: Event | null; conflicts: Event[]; pending: Event[] }
export type Doc = { id: string; date: string; text: string }
export type Summary = {
  measurements: Record<string, Reading[]>
  medicines: Medicine[]
  next_visit: { date: string } | null
  allergies: { text: string } | null
}
export type DashboardData = Summary & { documents: Doc[]; today: string }
export type Source = { origin: string; label: string; date: string }
export type Turn = { q: string; answer: string; sources: Source[]; followup?: boolean }
