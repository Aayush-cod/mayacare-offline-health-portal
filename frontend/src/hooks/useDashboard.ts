import { useEffect, useState } from 'react'
import { api } from '../api'
import type { DashboardData, Doc, Summary } from '../types'

export function useDashboard(page: string) {
  const [data, setData] = useState<DashboardData | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    Promise.all([api<Summary>('/summary'), api<Doc[]>('/documents'), api<{ today: string }>('/health')])
      .then(([s, documents, h]) => { setData({ ...s, documents, today: h.today }); setError('') })
      .catch((e) => setError(e.message))
  }, [page])
  return { data, error }
}
