import { useCallback, useEffect, useState } from 'react'

export function useAsync(fn, deps = []) {
  const [state, setState] = useState({ data: null, error: null, loading: true })
  const run = useCallback(async () => {
    setState((s) => ({ ...s, loading: true, error: null }))
    try { setState({ data: await fn(), error: null, loading: false }) }
    catch (e) { setState({ data: null, error: e, loading: false }) }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)
  useEffect(() => { run() }, [run])
  return { ...state, reload: run }
}

export const Spinner = ({ label = 'Loading…' }) => (
  <div role="status" className="flex items-center gap-3 text-moss-700 py-8 justify-center">
    <span className="size-5 rounded-full border-4 border-nest-200 border-t-nest-500 animate-spin" />{label}
  </div>
)

export const ErrorBox = ({ error, retry }) => error ? (
  <div role="alert" className="rounded-2xl bg-red-50 border border-red-200 text-red-800 px-4 py-3 flex items-center justify-between gap-3">
    <span>{error.message}</span>
    {retry && <button className="btn btn-danger btn-sm" onClick={retry}>Try again</button>}
  </div>
) : null

export const Empty = ({ emoji = '🪹', title, children }) => (
  <div className="text-center py-10 text-moss-700">
    <div className="text-5xl mb-2" aria-hidden>{emoji}</div>
    <p className="font-display text-xl font-bold">{title}</p>
    {children && <p className="mt-1 opacity-80">{children}</p>}
  </div>
)

export const Field = ({ label, children, hint }) => (
  <label className="block mb-3">
    <span className="label">{label}</span>{children}
    {hint && <span className="text-xs opacity-70">{hint}</span>}
  </label>
)

export const Avatar = ({ user, size = 40 }) => {
  const initials = (user?.full_name || '?').split(' ').map((w) => w[0]).slice(0, 2).join('').toUpperCase()
  return user?.avatar_url
    ? <img src={user.avatar_url} alt="" width={size} height={size} className="rounded-full object-cover" style={{ width: size, height: size }} />
    : <span aria-hidden className="rounded-full bg-nest-200 text-moss-900 font-extrabold flex items-center justify-center shrink-0"
        style={{ width: size, height: size, fontSize: size * 0.38 }}>{initials}</span>
}

export const Pager = ({ page, onPage }) => page && page.pages > 1 ? (
  <nav aria-label="Pagination" className="flex items-center justify-center gap-3 mt-5">
    <button className="btn btn-ghost btn-sm" disabled={page.page <= 1} onClick={() => onPage(page.page - 1)}>← Previous</button>
    <span className="text-sm font-bold">Page {page.page} of {page.pages}</span>
    <button className="btn btn-ghost btn-sm" disabled={page.page >= page.pages} onClick={() => onPage(page.page + 1)}>Next →</button>
  </nav>
) : null

export function Modal({ title, onClose, children }) {
  useEffect(() => {
    const h = (e) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', h); return () => window.removeEventListener('keydown', h)
  }, [onClose])
  return (
    <div className="fixed inset-0 z-50 bg-moss-900/50 flex items-center justify-center p-4" onClick={onClose}>
      <div role="dialog" aria-modal="true" aria-label={title} className="card max-w-lg w-full max-h-[90vh] overflow-auto" onClick={(e) => e.stopPropagation()}>
        <div className="flex justify-between items-start mb-3">
          <h2 className="text-2xl font-extrabold">{title}</h2>
          <button className="btn btn-ghost btn-sm" onClick={onClose} aria-label="Close">✕</button>
        </div>
        {children}
      </div>
    </div>
  )
}

export const fmtDate = (d, o = { dateStyle: 'medium' }) => d ? new Date(d).toLocaleDateString(undefined, o) : ''
export const fmtDateTime = (d) => d ? new Date(d).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' }) : ''
