import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, Route, Routes, useParams } from 'react-router-dom'
import L from 'leaflet'
import { api, qs } from '../api'
import { Avatar, Empty, ErrorBox, Field, Modal, Pager, Spinner, fmtDate, fmtDateTime, useAsync } from '../components/ui'
import { JoinForm } from './Communities'
import { Admin, Developer } from './Admin'

export default function CommunitySpace() {
  const { slug } = useParams()
  const community = useAsync(() => api(`/communities/${slug}`), [slug])
  const mine = useAsync(async () => (await api('/me/communities')).items.find((c) => c.slug === slug) || null, [slug])

  if (community.loading || mine.loading) return <Spinner />
  if (community.error) return <div className="card text-center"><Empty emoji="🔒" title="Community not found">It may be private. Ask an admin for an invite code.</Empty><Link className="btn btn-primary" to="/communities">Back to communities</Link></div>
  const c = community.data, m = mine.data
  const verified = m?.my_status === 'verified'
  const isAdmin = verified && ['admin', 'owner'].includes(m.my_role)

  return (
    <div>
      <div className="card bg-gradient-to-r from-moss-700 to-moss-500 !border-moss-900 text-white mb-6 !p-7">
        <div className="flex gap-2 mb-2"><span className="chip">{c.type}</span><span className="chip">{c.visibility}</span>{m && <span className="chip chip-amber">{m.my_role} · {m.my_status}</span>}</div>
        <h1 className="text-4xl font-extrabold">{c.name}</h1>
        <p className="mt-2 max-w-3xl opacity-90">{c.description}</p>
      </div>
      {!m && (
        <div className="card max-w-lg"><h2 className="text-2xl font-bold mb-2">Join this nest</h2><JoinForm slug={slug} onJoined={() => mine.reload()} /></div>
      )}
      {m && !verified && (
        <div className="card bg-nest-100"><h2 className="text-2xl font-bold">Your request is pending ⏳</h2><p className="mt-1">Two verified members need to vouch for you, or an admin can approve you. Share your name with people from this community!</p></div>
      )}
      {verified && (
        <>
          <Tabs isAdmin={isAdmin} />
          <Routes>
            <Route index element={<Members slug={slug} isAdmin={isAdmin} />} />
            <Route path="map" element={<MapTab slug={slug} />} />
            <Route path="mentors" element={<Mentors slug={slug} />} />
            <Route path="opportunities" element={<Opportunities slug={slug} isAdmin={isAdmin} />} />
            <Route path="events" element={<Events slug={slug} isAdmin={isAdmin} />} />
            <Route path="stats" element={<Stats slug={slug} />} />
            {isAdmin && <Route path="admin" element={<Admin slug={slug} role={m.my_role} />} />}
            {isAdmin && <Route path="developer" element={<Developer slug={slug} />} />}
          </Routes>
        </>
      )}
    </div>
  )
}

function Tabs({ isAdmin }) {
  const tabs = [['', 'Members'], ['map', 'Map'], ['mentors', 'Mentors'], ['opportunities', 'Opportunities'], ['events', 'Events'], ['stats', 'Stats'], ...(isAdmin ? [['admin', 'Admin'], ['developer', 'Developer']] : [])]
  return (
    <nav aria-label="Community sections" className="flex gap-1 overflow-x-auto mb-6 pb-1">
      {tabs.map(([p, label]) => (
        <NavLink key={p} to={p} end={p === ''} className={({ isActive }) => `px-4 py-2 rounded-full font-bold whitespace-nowrap ${isActive ? 'bg-nest-400 text-moss-900' : 'bg-white text-moss-700 border border-moss-100 hover:bg-moss-50'}`}>{label}</NavLink>
      ))}
    </nav>
  )
}

// ------------------------------------------------------------------ members
function Members({ slug }) {
  const [f, setF] = useState({ q: '', city: '', skill: '', cohort_id: '' })
  const [page, setPage] = useState(1)
  const cohorts = useAsync(() => api(`/communities/${slug}/cohorts`), [slug])
  const list = useAsync(() => api(`/communities/${slug}/members${qs({ ...f, page, per_page: 12 })}`), [slug, f, page])
  const pending = useAsync(() => api(`/communities/${slug}/members?status=pending`), [slug])
  const [err, setErr] = useState(null)
  const set = (k) => (e) => { setF({ ...f, [k]: e.target.value }); setPage(1) }
  const vouch = async (uid) => { setErr(null); try { await api(`/communities/${slug}/members/${uid}/vouch`, { method: 'POST' }); pending.reload(); list.reload() } catch (e) { setErr(e) } }
  return (
    <div className="space-y-6">
      {pending.data?.items.length > 0 && (
        <section className="card bg-nest-100">
          <h2 className="text-xl font-bold mb-2">Waiting for vouches ({pending.data.items.length})</h2>
          <p className="text-sm mb-3">Vouch for people you know. Two vouches verify a member.</p>
          <ErrorBox error={err} />
          <div className="grid md:grid-cols-2 gap-3">
            {pending.data.items.map((m) => (
              <div key={m.user_id} className="bg-white rounded-2xl p-3 flex items-center gap-3"><Avatar user={m.user} /><div className="flex-1"><b>{m.user.full_name}</b><br /><span className="text-xs">{m.vouch_count}/2 vouches</span></div>
                <button className="btn btn-primary btn-sm" onClick={() => vouch(m.user_id)}>Vouch</button></div>
            ))}
          </div>
        </section>
      )}
      <div className="grid sm:grid-cols-4 gap-3">
        <input className="input" placeholder="Search by name" aria-label="Search by name" value={f.q} onChange={set('q')} />
        <input className="input" placeholder="City" aria-label="City" value={f.city} onChange={set('city')} />
        <input className="input" placeholder="Skill (e.g. Python)" aria-label="Skill" value={f.skill} onChange={set('skill')} />
        <select className="input" aria-label="Cohort" value={f.cohort_id} onChange={set('cohort_id')}><option value="">All cohorts</option>{cohorts.data?.map((c) => <option key={c.id} value={c.id}>{c.label}</option>)}</select>
      </div>
      {list.loading ? <Spinner /> : <ErrorBox error={list.error} retry={list.reload} />}
      {list.data && (list.data.items.length === 0 ? <Empty title="No one matches these filters" /> : (
        <div className="grid md:grid-cols-3 gap-4">
          {list.data.items.map((m) => (
            <Link key={m.user_id} to={`/u/${m.user_id}`} className="card block hover:-translate-y-0.5 transition">
              <div className="flex items-center gap-3"><Avatar user={m.user} size={48} /><div><b className="text-lg leading-tight block">{m.user.full_name}</b><span className="text-sm opacity-80">{m.user.headline}</span></div></div>
              <div className="mt-3 flex flex-wrap gap-1.5">{m.cohort && <span className="chip chip-amber">{m.cohort.label}</span>}{m.user.open_to_mentor && <span className="chip">🎯 mentor</span>}{m.role !== 'member' && <span className="chip">{m.role}</span>}{(m.user.skills || []).slice(0, 3).map((s) => <span key={s} className="chip">{s}</span>)}</div>
              {m.user.city && <p className="text-sm mt-2">📍 {m.user.city}</p>}
            </Link>
          ))}
        </div>
      ))}
      <Pager page={list.data} onPage={setPage} />
    </div>
  )
}

// ------------------------------------------------------------------ map
const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))
function MapTab({ slug }) {
  const data = useAsync(() => api(`/communities/${slug}/map`), [slug])
  const el = useRef(null)
  useEffect(() => {
    if (!data.data || !el.current) return
    const map = L.map(el.current, { worldCopyJump: true }).setView([30, 10], 2)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© OpenStreetMap contributors', maxZoom: 18 }).addTo(map)
    const pts = data.data.points
    pts.forEach((p) => L.circleMarker([p.latitude, p.longitude], { radius: 8 + Math.min(p.count * 3, 18), color: '#1f5a3f', fillColor: '#f2a33a', fillOpacity: 0.85, weight: 2 })
      .addTo(map).bindPopup(`<b>${esc(p.city)}</b>${p.country ? `, ${esc(p.country)}` : ''}<br/>${p.count} member${p.count > 1 ? 's' : ''}<br/>${p.members.map((m) => esc(m.full_name)).join(', ')}`))
    if (pts.length) map.fitBounds(pts.map((p) => [p.latitude, p.longitude]), { padding: [40, 40], maxZoom: 5 })
    return () => map.remove()
  }, [data.data])
  if (data.loading) return <Spinner />
  return (
    <div>
      <ErrorBox error={data.error} />
      <p className="mb-3">Where our alumni are now. <span className="opacity-70">City-level only. We never show exact addresses.</span></p>
      <div ref={el} className="h-[480px] w-full rounded-3xl border border-nest-200" role="img" aria-label="World map of alumni locations" />
      {data.data?.points.length === 0 && <Empty emoji="🗺️" title="No locations yet">Members appear here once they set their city in their profile.</Empty>}
    </div>
  )
}

// ------------------------------------------------------------------ mentors
function Mentors({ slug }) {
  const list = useAsync(() => api(`/communities/${slug}/mentors`), [slug])
  const [ask, setAsk] = useState(null)
  return (
    <div>
      <p className="mb-4 max-w-3xl">Mentors ranked by a <b>transparent score</b>: skills (50) + industry (20) + city (15) + cohort (15). Set the skills you want to learn in <Link to="/profile" className="underline font-bold">your profile</Link> to improve the match.</p>
      {list.loading ? <Spinner /> : <ErrorBox error={list.error} retry={list.reload} />}
      {list.data?.length === 0 && <Empty emoji="🎯" title="No mentors available yet">Members can switch on “open to mentor” in their profile.</Empty>}
      <div className="grid md:grid-cols-2 gap-4">
        {list.data?.map((r) => (
          <div key={r.user.id} className="card">
            <div className="flex items-start gap-3">
              <Avatar user={r.user} size={52} />
              <div className="flex-1"><Link to={`/u/${r.user.id}`} className="font-display text-xl font-bold hover:underline">{r.user.full_name}</Link><p className="text-sm opacity-80">{r.user.headline}</p></div>
              <div className="text-center"><div className="size-14 rounded-full bg-nest-400 font-extrabold text-xl flex items-center justify-center" aria-label={`Match score ${r.score} out of 100`}>{r.score}</div><span className="text-[11px] font-bold">/ 100</span></div>
            </div>
            <ul className="mt-3 text-sm space-y-1">
              {Object.entries(r.breakdown).map(([k, v]) => <li key={k} className="flex items-center gap-2"><span className="w-20 capitalize">{k}</span><span className="flex-1 h-2 bg-moss-50 rounded-full overflow-hidden"><span className="block h-full bg-moss-500" style={{ width: `${(v / ({ skills: 50, industry: 20, city: 15, cohort: 15 }[k])) * 100}%` }} /></span><b className="w-6 text-right">{v}</b></li>)}
            </ul>
            <p className="text-sm mt-2">{r.why.length ? r.why.join(' · ') : 'No overlap yet'}</p>
            <button className="btn btn-primary btn-sm mt-3" onClick={() => setAsk(r.user)}>Request mentorship</button>
          </div>
        ))}
      </div>
      {ask && <AskMentor slug={slug} mentor={ask} onClose={() => setAsk(null)} />}
    </div>
  )
}

function AskMentor({ slug, mentor, onClose }) {
  const [topic, setTopic] = useState('')
  const [err, setErr] = useState(null)
  const [done, setDone] = useState(false)
  const submit = async (e) => { e.preventDefault(); setErr(null); try { await api(`/communities/${slug}/mentorships`, { method: 'POST', body: { mentor_id: mentor.id, topic } }); setDone(true) } catch (x) { setErr(x) } }
  return (
    <Modal title={`Ask ${mentor.full_name}`} onClose={onClose}>
      {done ? <><p className="mb-4">Request sent 🎉 {mentor.full_name} will see it on their dashboard.</p><button className="btn btn-primary" onClick={onClose}>Close</button></> : (
        <form onSubmit={submit}><Field label="What would you like help with?"><input className="input" required minLength={3} value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="e.g. Moving into data engineering" /></Field><ErrorBox error={err} /><button className="btn btn-primary w-full mt-3">Send request</button></form>
      )}
    </Modal>
  )
}

// ------------------------------------------------------------------ opportunities
function Opportunities({ slug }) {
  const [f, setF] = useState({ type: '', city: '' })
  const [page, setPage] = useState(1)
  const [adding, setAdding] = useState(false)
  const list = useAsync(() => api(`/communities/${slug}/opportunities${qs({ ...f, page, per_page: 10 })}`), [slug, f, page])
  return (
    <div>
      <div className="flex flex-wrap gap-3 mb-5 items-center">
        <select className="input max-w-44" aria-label="Type" value={f.type} onChange={(e) => { setF({ ...f, type: e.target.value }); setPage(1) }}><option value="">All types</option><option>job</option><option>internship</option><option>freelance</option></select>
        <input className="input max-w-44" placeholder="City" aria-label="City" value={f.city} onChange={(e) => { setF({ ...f, city: e.target.value }); setPage(1) }} />
        <button className="btn btn-primary ml-auto" onClick={() => setAdding(true)}>+ Post an opportunity</button>
      </div>
      {list.loading ? <Spinner /> : <ErrorBox error={list.error} retry={list.reload} />}
      {list.data?.items.length === 0 && <Empty emoji="💼" title="No opportunities yet">Be the first to share one with your fellow alumni.</Empty>}
      <div className="space-y-3">
        {list.data?.items.map((o) => (
          <article key={o.id} className="card flex flex-wrap gap-4 justify-between">
            <div>
              <div className="flex gap-2 mb-1"><span className="chip chip-amber">{o.type}</span>{o.remote && <span className="chip">remote</span>}{o.referral_available && <span className="chip">🤝 referral available</span>}</div>
              <h3 className="text-xl font-bold">{o.title} <span className="font-sans font-semibold opacity-70">· {o.company}</span></h3>
              <p className="text-sm mt-1">{o.city && `📍 ${o.city} · `}Posted by {o.poster?.full_name}{o.deadline && ` · deadline ${fmtDate(o.deadline)}`}</p>
              {o.description && <p className="mt-2">{o.description}</p>}
            </div>
            {o.apply_url && <a className="btn btn-primary h-fit" href={o.apply_url} target="_blank" rel="noreferrer">Apply ↗</a>}
          </article>
        ))}
      </div>
      <Pager page={list.data} onPage={setPage} />
      {adding && <OppForm slug={slug} onClose={() => setAdding(false)} onDone={() => { setAdding(false); list.reload() }} />}
    </div>
  )
}

function OppForm({ slug, onClose, onDone }) {
  const [f, setF] = useState({ type: 'job', title: '', company: '', city: '', remote: false, apply_url: '', description: '', referral_available: false })
  const [err, setErr] = useState(null)
  const set = (k) => (e) => setF({ ...f, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })
  const submit = async (e) => {
    e.preventDefault(); setErr(null)
    const body = Object.fromEntries(Object.entries(f).map(([k, v]) => [k, v === '' ? null : v]))
    try { await api(`/communities/${slug}/opportunities`, { method: 'POST', body }); onDone() } catch (x) { setErr(x) }
  }
  return (
    <Modal title="Post an opportunity" onClose={onClose}>
      <form onSubmit={submit}>
        <Field label="Type"><select className="input" value={f.type} onChange={set('type')}><option>job</option><option>internship</option><option>freelance</option></select></Field>
        <Field label="Title"><input className="input" required value={f.title} onChange={set('title')} /></Field>
        <div className="grid grid-cols-2 gap-3"><Field label="Company"><input className="input" required value={f.company} onChange={set('company')} /></Field><Field label="City"><input className="input" value={f.city} onChange={set('city')} /></Field></div>
        <Field label="Apply link"><input className="input" type="url" placeholder="https://" value={f.apply_url} onChange={set('apply_url')} /></Field>
        <Field label="Description"><textarea className="input" rows={3} value={f.description} onChange={set('description')} /></Field>
        <label className="flex gap-2 mb-2"><input type="checkbox" checked={f.remote} onChange={set('remote')} /> Remote</label>
        <label className="flex gap-2 mb-3"><input type="checkbox" checked={f.referral_available} onChange={set('referral_available')} /> I can refer candidates</label>
        <ErrorBox error={err} /><button className="btn btn-primary w-full mt-3">Publish</button>
      </form>
    </Modal>
  )
}

// ------------------------------------------------------------------ events
function Events({ slug, isAdmin }) {
  const [page, setPage] = useState(1)
  const [adding, setAdding] = useState(false)
  const list = useAsync(() => api(`/communities/${slug}/events${qs({ page, per_page: 10 })}`), [slug, page])
  const rsvp = async (e, on) => { await api(`/events/${e.id}/rsvp`, on ? { method: 'PUT', body: { status: 'going' } } : { method: 'DELETE' }); list.reload() }
  const ics = async (e) => {
    const res = await api(`/events/${e.id}/calendar.ics`, { raw: true })
    const url = URL.createObjectURL(await res.blob())
    Object.assign(document.createElement('a'), { href: url, download: `event-${e.id}.ics` }).click()
  }
  return (
    <div>
      {isAdmin && <div className="mb-5 text-right"><button className="btn btn-primary" onClick={() => setAdding(true)}>+ Create an event</button></div>}
      {list.loading ? <Spinner /> : <ErrorBox error={list.error} retry={list.reload} />}
      {list.data?.items.length === 0 && <Empty emoji="📅" title="No events yet">{isAdmin ? 'Create the first one.' : 'Admins can create events.'}</Empty>}
      <div className="grid md:grid-cols-2 gap-4">
        {list.data?.items.map((e) => (
          <article key={e.id} className="card">
            <p className="chip chip-amber mb-2">{fmtDateTime(e.starts_at)}</p>
            <h3 className="text-xl font-bold">{e.title}</h3>
            <p className="text-sm mt-1">{e.location ? `📍 ${e.location}` : e.online_url && <a className="underline" href={e.online_url} target="_blank" rel="noreferrer">🔗 Online</a>}</p>
            {e.description && <p className="mt-2">{e.description}</p>}
            <p className="text-sm font-bold mt-2 text-moss-500">{e.going_count} going</p>
            <div className="mt-3 flex gap-2 flex-wrap">
              {e.my_rsvp ? <button className="btn btn-ghost btn-sm" onClick={() => rsvp(e, false)}>✓ Going · cancel</button> : <button className="btn btn-primary btn-sm" onClick={() => rsvp(e, true)}>I'm going</button>}
              <button className="btn btn-ghost btn-sm" onClick={() => ics(e)}>Add to calendar (.ics)</button>
            </div>
          </article>
        ))}
      </div>
      <Pager page={list.data} onPage={setPage} />
      {adding && <EventForm slug={slug} onClose={() => setAdding(false)} onDone={() => { setAdding(false); list.reload() }} />}
    </div>
  )
}

function EventForm({ slug, onClose, onDone }) {
  const [f, setF] = useState({ title: '', starts_at: '', location: '', online_url: '', description: '' })
  const [err, setErr] = useState(null)
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const submit = async (e) => {
    e.preventDefault(); setErr(null)
    const body = Object.fromEntries(Object.entries(f).map(([k, v]) => [k, v === '' ? null : v]))
    try { await api(`/communities/${slug}/events`, { method: 'POST', body }); onDone() } catch (x) { setErr(x) }
  }
  return (
    <Modal title="Create an event" onClose={onClose}>
      <form onSubmit={submit}>
        <Field label="Title"><input className="input" required value={f.title} onChange={set('title')} /></Field>
        <Field label="Starts at"><input className="input" type="datetime-local" required value={f.starts_at} onChange={set('starts_at')} /></Field>
        <Field label="Location"><input className="input" value={f.location} onChange={set('location')} /></Field>
        <Field label="Online link"><input className="input" type="url" value={f.online_url} onChange={set('online_url')} /></Field>
        <Field label="Description"><textarea className="input" rows={3} value={f.description} onChange={set('description')} /></Field>
        <ErrorBox error={err} /><button className="btn btn-primary w-full mt-3">Create</button>
      </form>
    </Modal>
  )
}

// ------------------------------------------------------------------ stats
function Stats({ slug }) {
  const s = useAsync(() => api(`/communities/${slug}/stats`), [slug])
  if (s.loading) return <Spinner />
  if (s.error) return <ErrorBox error={s.error} retry={s.reload} />
  const d = s.data
  const Bars = ({ title, rows, k }) => {
    const max = Math.max(1, ...rows.map((r) => r.count))
    return (
      <section className="card"><h2 className="text-xl font-bold mb-3">{title}</h2>
        {rows.length === 0 && <p className="opacity-70">No data yet.</p>}
        {rows.map((r) => <div key={r[k]} className="flex items-center gap-3 mb-1.5 text-sm"><span className="w-36 truncate">{r[k]}</span><span className="flex-1 h-3 bg-moss-50 rounded-full overflow-hidden"><span className="block h-full bg-nest-400" style={{ width: `${(r.count / max) * 100}%` }} /></span><b className="w-6 text-right">{r.count}</b></div>)}
      </section>
    )
  }
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[['Members', d.total_members], ['Waiting', d.pending_members], ['Mentors', d.mentors_available], ['Opportunities', d.open_opportunities]].map(([l, v]) => <div key={l} className="card text-center"><div className="font-display text-4xl font-extrabold text-moss-700">{v}</div><div className="font-bold">{l}</div></div>)}
      </div>
      <div className="grid md:grid-cols-2 gap-5">
        <Bars title="Members per cohort" rows={d.members_per_cohort} k="cohort" /><Bars title="Top skills" rows={d.top_skills} k="skill" />
        <Bars title="Top cities" rows={d.top_cities} k="city" /><Bars title="Industries" rows={d.industries} k="industry" />
      </div>
    </div>
  )
}
