import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Avatar, Empty, ErrorBox, Field, Modal, Spinner, fmtDate, useAsync } from '../components/ui'

export default function Profile() {
  const { id } = useParams()
  const { user } = useAuth()
  return id && +id !== user.id ? <Other id={id} /> : <Mine />
}

function Other({ id }) {
  const p = useAsync(() => api(`/users/${id}`), [id])
  if (p.loading) return <Spinner />
  if (p.error) return <ErrorBox error={p.error} />
  const u = p.data
  return (
    <div className="max-w-3xl mx-auto space-y-5">
      <div className="card flex items-center gap-4"><Avatar user={u} size={72} /><div><h1 className="text-3xl font-extrabold">{u.full_name}</h1><p>{u.headline}</p>{u.city && <p className="text-sm">📍 {u.city}{u.country && `, ${u.country}`}</p>}</div></div>
      {u.visibility === 'limited' ? <div className="card"><Empty emoji="🔒" title="Limited profile">You only see the full profile of people who share a community with you.</Empty></div> : (
        <>
          <div className="card flex flex-wrap gap-2">{u.open_to_mentor && <span className="chip chip-amber">🎯 open to mentor</span>}{u.industry && <span className="chip">{u.industry}</span>}{u.skills?.map((s) => <span key={s} className="chip">{s}</span>)}{u.wants_to_learn?.map((s) => <span key={s} className="chip chip-amber">learning: {s}</span>)}</div>
          <Timeline items={u.experiences} />
        </>
      )}
    </div>
  )
}

export const Timeline = ({ items, onDelete }) => (
  <section className="card"><h2 className="text-2xl font-bold mb-3">Where are they now: career timeline</h2>
    {!items?.length ? <p className="opacity-70">No experience added yet.</p> : (
      <ol className="border-l-4 border-nest-200 ml-2 space-y-4">
        {items.map((e) => <li key={e.id} className="pl-5 relative"><span className="absolute -left-[11px] top-1 size-4 rounded-full bg-nest-400 border-2 border-white" aria-hidden />
          <b className="text-lg">{e.title}</b> <span className="opacity-70">at {e.organization}</span><br /><span className="text-sm">{fmtDate(e.start_date, { year: 'numeric', month: 'short' })} – {e.end_date ? fmtDate(e.end_date, { year: 'numeric', month: 'short' }) : 'present'}{e.city && ` · ${e.city}`}</span>
          {onDelete && <button className="ml-3 text-sm text-red-700 underline" onClick={() => onDelete(e.id)}>remove</button>}</li>)}
      </ol>)}
  </section>
)

function Mine() {
  const { user, reload } = useAuth()
  const [f, setF] = useState(null)
  const [skills, setSkills] = useState({ skills: '', wants: '' })
  const [msg, setMsg] = useState(null)
  const [err, setErr] = useState(null)
  const me = useAsync(() => api('/me'))
  useEffect(() => {
    if (me.data) {
      setF({ full_name: me.data.full_name, headline: me.data.headline || '', city: me.data.city || '', industry: me.data.industry || '', open_to_mentor: me.data.open_to_mentor })
      setSkills({ skills: me.data.skills.join(', '), wants: me.data.wants_to_learn.join(', ') })
    }
  }, [me.data])
  const [exp, setExp] = useState({ title: '', organization: '', city: '', start_date: '', end_date: '' })
  const [adding, setAdding] = useState(false)
  if (!f) return <Spinner />
  const set = (k) => (e) => setF({ ...f, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })
  const list = (s) => s.split(',').map((x) => x.trim()).filter(Boolean)
  const save = async (e) => {
    e.preventDefault(); setErr(null); setMsg(null)
    try {
      await api('/me', { method: 'PATCH', body: { ...f, headline: f.headline || null, city: f.city || null, industry: f.industry || null } })
      await api('/me/skills', { method: 'PUT', body: { skills: list(skills.skills), wants_to_learn: list(skills.wants) } })
      await reload(); me.reload(); setMsg('Profile saved ✓')
    } catch (x) { setErr(x) }
  }
  const addExp = async (e) => {
    e.preventDefault(); setErr(null)
    try { await api('/me/experiences', { method: 'POST', body: { ...exp, city: exp.city || null, end_date: exp.end_date || null } }); setAdding(false); setExp({ title: '', organization: '', city: '', start_date: '', end_date: '' }); me.reload() } catch (x) { setErr(x) }
  }
  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <h1 className="text-4xl font-extrabold">My profile</h1>
      <form onSubmit={save} className="card">
        <div className="flex items-center gap-4 mb-4"><Avatar user={user} size={64} /><span className="opacity-70">{user.email}</span></div>
        <Field label="Full name"><input className="input" required value={f.full_name} onChange={set('full_name')} /></Field>
        <Field label="Headline"><input className="input" value={f.headline} onChange={set('headline')} placeholder="e.g. Data engineer at Orange" /></Field>
        <div className="grid sm:grid-cols-2 gap-3"><Field label="City" hint="Shown on the map at city level only."><input className="input" value={f.city} onChange={set('city')} /></Field><Field label="Industry"><input className="input" value={f.industry} onChange={set('industry')} /></Field></div>
        <Field label="My skills" hint="Comma separated"><input className="input" value={skills.skills} onChange={(e) => setSkills({ ...skills, skills: e.target.value })} placeholder="Python, SQL, Docker" /></Field>
        <Field label="Skills I want to learn" hint="Used to find you the best mentor"><input className="input" value={skills.wants} onChange={(e) => setSkills({ ...skills, wants: e.target.value })} /></Field>
        <label className="flex items-center gap-3 mb-4 font-bold"><input type="checkbox" className="size-5" checked={f.open_to_mentor} onChange={set('open_to_mentor')} />I'm open to mentor other members</label>
        <ErrorBox error={err} />{msg && <p role="status" className="font-bold text-moss-500 mb-2">{msg}</p>}
        <button className="btn btn-primary">Save profile</button>
      </form>
      <Timeline items={me.data?.experiences} onDelete={async (id) => { await api(`/me/experiences/${id}`, { method: 'DELETE' }); me.reload() }} />
      <button className="btn btn-amber" onClick={() => setAdding(true)}>+ Add experience</button>
      {adding && (
        <Modal title="Add an experience" onClose={() => setAdding(false)}>
          <form onSubmit={addExp}>
            <Field label="Title"><input className="input" required value={exp.title} onChange={(e) => setExp({ ...exp, title: e.target.value })} /></Field>
            <Field label="Organization"><input className="input" required value={exp.organization} onChange={(e) => setExp({ ...exp, organization: e.target.value })} /></Field>
            <Field label="City"><input className="input" value={exp.city} onChange={(e) => setExp({ ...exp, city: e.target.value })} /></Field>
            <div className="grid grid-cols-2 gap-3"><Field label="Start"><input className="input" type="date" required value={exp.start_date} onChange={(e) => setExp({ ...exp, start_date: e.target.value })} /></Field><Field label="End (empty = present)"><input className="input" type="date" value={exp.end_date} onChange={(e) => setExp({ ...exp, end_date: e.target.value })} /></Field></div>
            <ErrorBox error={err} /><button className="btn btn-primary w-full mt-2">Add</button>
          </form>
        </Modal>
      )}
      <Security />
    </div>
  )
}

function Security() {
  const { user, reload } = useAuth()
  const [setup, setSetup] = useState(null)
  const [code, setCode] = useState('')
  const [backup, setBackup] = useState(null)
  const [err, setErr] = useState(null)
  const run = (fn) => async (e) => { e?.preventDefault(); setErr(null); try { await fn() } catch (x) { setErr(x) } }
  const start = run(async () => setSetup(await api('/auth/2fa/setup', { method: 'POST' })))
  const enable = run(async () => { const r = await api('/auth/2fa/enable', { method: 'POST', body: { code } }); setBackup(r.backup_codes); setSetup(null); setCode(''); await reload() })
  const disable = run(async () => { await api('/auth/2fa/disable', { method: 'POST', body: { code } }); setCode(''); await reload() })
  return (
    <section id="security" className="card">
      <h2 className="text-2xl font-bold mb-1">Security · two-factor authentication</h2>
      <p className="text-sm mb-3">Second factor = something you <b>have</b>: an authenticator app on your phone (Google Authenticator, Microsoft Authenticator…).</p>
      <ErrorBox error={err} />
      {backup && <div role="status" className="rounded-2xl bg-nest-100 p-4 my-3"><b>Backup codes. Save them somewhere safe, each works once.</b><div className="grid grid-cols-2 gap-1 mt-2 font-mono font-bold">{backup.map((c) => <code key={c} className="select-all">{c}</code>)}</div><button className="btn btn-ghost btn-sm mt-3" onClick={() => setBackup(null)}>I saved them</button></div>}
      {user.two_factor_enabled ? (
        <form onSubmit={disable} className="flex gap-3 items-end flex-wrap"><span className="chip !text-sm">✓ 2FA is on</span><Field label="Enter a current code to turn it off"><input className="input" value={code} onChange={(e) => setCode(e.target.value)} inputMode="numeric" /></Field><button className="btn btn-danger mb-3" disabled={!code}>Disable 2FA</button></form>
      ) : setup ? (
        <form onSubmit={enable} className="grid sm:grid-cols-[200px_1fr] gap-5 items-center">
          <img src={setup.qr_code} alt="QR code to scan with your authenticator app" className="w-48 rounded-2xl border border-nest-200" />
          <div><p className="mb-2">1. Scan the QR code. 2. Type the 6-digit code the app shows.</p><p className="text-xs mb-2">Can't scan? Secret: <code className="select-all font-bold">{setup.secret}</code></p>
            <input className="input mb-3" inputMode="numeric" placeholder="123456" autoComplete="one-time-code" value={code} onChange={(e) => setCode(e.target.value)} /><button className="btn btn-primary" disabled={!code}>Turn on 2FA</button></div>
        </form>
      ) : <button className="btn btn-primary" onClick={start}>Set up 2FA</button>}
    </section>
  )
}
