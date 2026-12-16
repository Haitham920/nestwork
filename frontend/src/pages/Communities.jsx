import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, qs } from '../api'
import { Empty, ErrorBox, Field, Modal, Pager, Spinner, useAsync } from '../components/ui'

export default function Communities() {
  const [page, setPage] = useState(1)
  const [q, setQ] = useState('')
  const [creating, setCreating] = useState(false)
  const [joining, setJoining] = useState(false)
  const list = useAsync(() => api(`/communities${qs({ page, per_page: 9, q })}`), [page, q])
  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-3 mb-6">
        <div><h1 className="text-4xl font-extrabold">Communities</h1><p>Public nests you can join, or start your own.</p></div>
        <div className="flex gap-2"><button className="btn btn-ghost" onClick={() => setJoining(true)}>I have an invite code</button><button className="btn btn-primary" onClick={() => setCreating(true)}>+ Create a community</button></div>
      </div>
      <input className="input mb-5 max-w-sm" placeholder="Search by name…" aria-label="Search communities" value={q} onChange={(e) => { setQ(e.target.value); setPage(1) }} />
      {list.loading ? <Spinner /> : <ErrorBox error={list.error} retry={list.reload} />}
      {list.data && (list.data.items.length === 0 ? <Empty title="No community found" /> : (
        <div className="grid md:grid-cols-3 gap-4">
          {list.data.items.map((c) => (
            <Link key={c.id} to={`/c/${c.slug}`} className="card block hover:-translate-y-0.5 transition">
              <span className="chip mb-2">{c.type}</span>
              <h3 className="text-xl font-bold leading-tight">{c.name}</h3>
              <p className="text-sm mt-2 line-clamp-3">{c.description}</p>
              <p className="text-sm mt-2 font-bold text-moss-500">{c.member_count} members</p>
            </Link>
          ))}
        </div>
      ))}
      <Pager page={list.data} onPage={setPage} />
      {creating && <CreateModal onClose={() => setCreating(false)} />}
      {joining && <JoinByCode onClose={() => setJoining(false)} />}
    </div>
  )
}

function CreateModal({ onClose }) {
  const nav = useNavigate()
  const [f, setF] = useState({ name: '', type: 'club', description: '', visibility: 'public' })
  const [error, setError] = useState(null)
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const submit = async (e) => {
    e.preventDefault(); setError(null)
    try { const c = await api('/communities', { method: 'POST', body: f }); nav(`/c/${c.slug}`) } catch (err) { setError(err) }
  }
  return (
    <Modal title="Create your Nestwork" onClose={onClose}>
      <form onSubmit={submit}>
        <Field label="Name"><input className="input" required minLength={2} value={f.name} onChange={set('name')} placeholder="e.g. Robotics Club Alumni" /></Field>
        <div className="grid grid-cols-2 gap-3">
          <Field label="Type"><select className="input" value={f.type} onChange={set('type')}>{['club', 'bootcamp', 'school', 'ngo', 'program', 'other'].map((t) => <option key={t}>{t}</option>)}</select></Field>
          <Field label="Visibility"><select className="input" value={f.visibility} onChange={set('visibility')}><option>public</option><option>private</option></select></Field>
        </div>
        <Field label="Description"><textarea className="input" rows={3} value={f.description} onChange={set('description')} /></Field>
        <ErrorBox error={error} />
        <button className="btn btn-primary w-full mt-3">Create community</button>
      </form>
    </Modal>
  )
}

export function JoinForm({ slug, onJoined }) {
  const [code, setCode] = useState('')
  const [error, setError] = useState(null)
  const submit = async (e) => {
    e.preventDefault(); setError(null)
    try { onJoined(await api(`/communities/${slug}/join`, { method: 'POST', body: code ? { invite_code: code } : {} })) } catch (err) { setError(err) }
  }
  return (
    <form onSubmit={submit}>
      <Field label="Invite code" hint="Leave empty to request to join: two members must vouch for you."><input className="input" value={code} onChange={(e) => setCode(e.target.value)} /></Field>
      <ErrorBox error={error} />
      <button className="btn btn-primary w-full mt-3">{code ? 'Join with code' : 'Request to join'}</button>
    </form>
  )
}

function JoinByCode({ onClose }) {
  const nav = useNavigate()
  const [slug, setSlug] = useState('')
  return (
    <Modal title="Join with an invite code" onClose={onClose}>
      <Field label="Community slug" hint="The last part of its address, e.g. insat-robotics"><input className="input" value={slug} onChange={(e) => setSlug(e.target.value.trim())} /></Field>
      {slug && <JoinForm slug={slug} onJoined={() => nav(`/c/${slug}`)} />}
    </Modal>
  )
}
