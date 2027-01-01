export async function api<T = any>(path: string, options?: RequestInit): Promise<T> {
  const r = await fetch(`/api${path}`, options)
  if (!r.ok) {
    const body = await r.json().catch(() => null)
    throw new Error(typeof body?.detail === 'string' ? body.detail : `Request failed (${r.status})`)
  }
  return (r.status === 204 ? null : await r.json()) as T
}
export const send = (method: string, body: unknown): RequestInit =>
  ({ method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
export const niceDate = (iso: string) => iso
  ? new Date(`${iso}T00:00`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
  : 'No date'
export const docName = (id: string) => id.replace(/^\d+_/, '').replace(/_\d{4}-\d{2}-\d{2}$/, '').replaceAll('_', ' ')
