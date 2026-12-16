import { useState } from 'react'
import { API, api } from '../api'
import { Avatar, Empty, ErrorBox, Field, Spinner, fmtDate, useAsync } from '../components/ui'

const Section = ({ title, children, hint }) => <section className="card"><h2 className="text-2xl font-bold">{title}</h2>{hint && <p className="text-sm mb-3 opacity-80">{hint}</p>}<div className="mt-3">{children}</div></section>

export function Admin({ slug, role }) {
  const [err, setErr] = useState(null)
  const members = useAsync(() => api(`/communities/${slug}/members?per_page=100`), [slug])
  const pending = useAsync(() => api(`/communities/${slug}/members?status=pending`), [slug])
  const cohorts = useAsync(() => api(`/communities/${slug}/cohorts`), [slug])
  const invites = useAsync(() => api(`/communities/${slug}/invitations`), [slug])
  const [newCohort, setNewCohort] = useState({ label: '', year: '' })
  const [inv, setInv] = useState({ max_uses: 10, cohort_id: '' })
  const act = (fn) => async (...a) => { setErr(null); try { await fn(...a); [members, pending, cohorts, invites].forEach((x) => x.reload()) } catch (e) { setErr(e) } }
  const patch = act((uid, body) => api(`/communities/${slug}/members/${uid}`, { method: 'PATCH', body }))
  const remove = act((uid) => api(`/communities/${slug}/members/${uid}`, { method: 'DELETE' }))
  const addCohort = act(async (e) => { e.preventDefault(); await api(`/communities/${slug}/cohorts`, { method: 'POST', body: { label: newCohort.label, year: newCohort.year ? +newCohort.year : null } }); setNewCohort({ label: '', year: '' }) })
  const delCohort = act((id) => api(`/communities/${slug}/cohorts/${id}`, { method: 'DELETE' }))
  const addInv = act(async (e) => { e.preventDefault(); await api(`/communities/${slug}/invitations`, { method: 'POST', body: { max_uses: +inv.max_uses, cohort_id: inv.cohort_id ? +inv.cohort_id : null } }) })
  const delInv = act((id) => api(`/communities/${slug}/invitations/${id}`, { method: 'DELETE' }))

  return (
    <div className="space-y-6">
      <ErrorBox error={err} />
      <Section title="Pending members" hint="Two vouches verify a member automatically. As an admin you can also approve directly.">
        {pending.loading ? <Spinner /> : pending.data?.items.length === 0 ? <Empty emoji="✅" title="Nobody is waiting" /> : pending.data?.items.map((m) => (
          <div key={m.user_id} className="flex items-center gap-3 py-2 border-b border-nest-100 last:border-0"><Avatar user={m.user} /><div className="flex-1"><b>{m.user.full_name}</b> <span className="chip">{m.vouch_count}/2 vouches</span></div>
            <button className="btn btn-primary btn-sm" onClick={() => patch(m.user_id, { status: 'verified' })}>Approve</button><button className="btn btn-danger btn-sm" onClick={() => remove(m.user_id)}>Reject</button></div>
        ))}
      </Section>

      <Section title="Invitations" hint="Anyone with a valid code joins as a verified member.">
        <form onSubmit={addInv} className="flex flex-wrap gap-3 items-end mb-4">
          <Field label="Max uses"><input className="input w-28" type="number" min="1" value={inv.max_uses} onChange={(e) => setInv({ ...inv, max_uses: e.target.value })} /></Field>
          <Field label="Cohort (optional)"><select className="input" value={inv.cohort_id} onChange={(e) => setInv({ ...inv, cohort_id: e.target.value })}><option value="">—</option>{cohorts.data?.map((c) => <option key={c.id} value={c.id}>{c.label}</option>)}</select></Field>
          <button className="btn btn-amber mb-3">Generate code</button>
        </form>
        {invites.data?.map((i) => (
          <div key={i.id} className="flex items-center gap-3 py-2 border-b border-nest-100 last:border-0"><code className="bg-nest-100 rounded-lg px-2 py-1 font-bold select-all">{i.code}</code><span className="flex-1 text-sm">{i.uses}/{i.max_uses} used{i.expires_at && ` · expires ${fmtDate(i.expires_at)}`}</span><button className="btn btn-danger btn-sm" onClick={() => delInv(i.id)}>Revoke</button></div>
        ))}
      </Section>

      <Section title="Cohorts">
        <form onSubmit={addCohort} className="flex flex-wrap gap-3 items-end mb-3">
          <Field label="Label"><input className="input" required placeholder="Class of 2024" value={newCohort.label} onChange={(e) => setNewCohort({ ...newCohort, label: e.target.value })} /></Field>
          <Field label="Year"><input className="input w-28" type="number" value={newCohort.year} onChange={(e) => setNewCohort({ ...newCohort, year: e.target.value })} /></Field>
          <button className="btn btn-amber mb-3">Add cohort</button>
        </form>
        <div className="flex flex-wrap gap-2">{cohorts.data?.map((c) => <span key={c.id} className="chip chip-amber !text-sm">{c.label}<button aria-label={`Delete ${c.label}`} className="ml-2 font-extrabold" onClick={() => delCohort(c.id)}>×</button></span>)}</div>
      </Section>

      <Section title="Members & roles" hint={role === 'owner' ? 'You are the owner: you can promote admins.' : 'Only the owner can grant admin roles.'}>
        {members.data?.items.map((m) => (
          <div key={m.user_id} className="flex items-center gap-3 py-2 border-b border-nest-100 last:border-0 flex-wrap"><Avatar user={m.user} size={34} /><b className="flex-1 min-w-32">{m.user.full_name}</b>
            <select className="input !w-auto !py-1" aria-label={`Role of ${m.user.full_name}`} disabled={m.role === 'owner' || (role !== 'owner' && m.role === 'admin')} value={m.role} onChange={(e) => patch(m.user_id, { role: e.target.value })}>
              <option>member</option>{role === 'owner' && <option>admin</option>}{m.role === 'owner' && <option>owner</option>}</select>
            {m.role !== 'owner' && <><button className="btn btn-ghost btn-sm" onClick={() => patch(m.user_id, { status: 'suspended' })}>Suspend</button><button className="btn btn-danger btn-sm" onClick={() => remove(m.user_id)}>Remove</button></>}</div>
        ))}
      </Section>
    </div>
  )
}

export function Developer({ slug }) {
  const [err, setErr] = useState(null)
  const keys = useAsync(() => api(`/communities/${slug}/api-keys`), [slug])
  const hooks = useAsync(() => api(`/communities/${slug}/webhooks`), [slug])
  const [name, setName] = useState('')
  const [fresh, setFresh] = useState(null)
  const [hook, setHook] = useState({ url: '', events: ['opportunity.created'] })
  const [testRes, setTestRes] = useState({})
  const run = (fn) => async (...a) => { setErr(null); try { await fn(...a) } catch (e) { setErr(e) } }
  const create = run(async (e) => { e.preventDefault(); setFresh(await api(`/communities/${slug}/api-keys`, { method: 'POST', body: { name } })); setName(''); keys.reload() })
  const revoke = run(async (id) => { await api(`/communities/${slug}/api-keys/${id}`, { method: 'DELETE' }); keys.reload() })
  const addHook = run(async (e) => { e.preventDefault(); await api(`/communities/${slug}/webhooks`, { method: 'POST', body: hook }); setHook({ ...hook, url: '' }); hooks.reload() })
  const delHook = run(async (id) => { await api(`/communities/${slug}/webhooks/${id}`, { method: 'DELETE' }); hooks.reload() })
  const test = run(async (id) => { const r = await api(`/communities/${slug}/webhooks/${id}/test`, { method: 'POST' }); setTestRes((t) => ({ ...t, [id]: r.response })) })
  const toggle = (ev) => setHook((h) => ({ ...h, events: h.events.includes(ev) ? h.events.filter((x) => x !== ev) : [...h.events, ev] }))
  const curl = `curl -H "X-API-Key: YOUR_KEY" ${API}/api/v1/public/communities/${slug}/opportunities`

  return (
    <div className="space-y-6">
      <ErrorBox error={err} />
      <Section title="API keys" hint="Let your community's own website read opportunities and events. Free tier: 100 requests per hour.">
        {fresh && <div role="status" className="rounded-2xl bg-nest-100 p-4 mb-4"><b>Copy your key now. It won't be shown again.</b><code className="block mt-2 bg-white rounded-xl p-3 break-all select-all">{fresh.key}</code><button className="btn btn-ghost btn-sm mt-2" onClick={() => setFresh(null)}>I saved it</button></div>}
        <form onSubmit={create} className="flex gap-3 items-end mb-3"><Field label="Key name"><input className="input" required placeholder="Club website" value={name} onChange={(e) => setName(e.target.value)} /></Field><button className="btn btn-amber mb-3">Create key</button></form>
        {keys.data?.map((k) => <div key={k.id} className="flex items-center gap-3 py-2 border-b border-nest-100 last:border-0"><code className="font-bold">{k.prefix}…</code><span className="flex-1 text-sm">{k.name} · {k.scopes.join(', ')}{k.last_used_at && ` · last used ${fmtDate(k.last_used_at)}`}</span>{k.revoked ? <span className="chip">revoked</span> : <button className="btn btn-danger btn-sm" onClick={() => revoke(k.id)}>Revoke</button>}</div>)}
        <p className="text-sm mt-4 mb-1 font-bold">Try it:</p><pre className="bg-moss-900 text-nest-100 rounded-2xl p-3 text-xs overflow-auto">{curl}</pre>
      </Section>

      <Section title="Webhooks" hint="We POST a JSON event to your URL. Each request is signed: X-Nestwork-Signature = sha256 HMAC(secret, timestamp + '.' + body).">
        <form onSubmit={addHook} className="mb-4">
          <Field label="Receiver URL"><input className="input" type="url" required placeholder="https://example.com/hooks/nestwork" value={hook.url} onChange={(e) => setHook({ ...hook, url: e.target.value })} /></Field>
          <div className="flex gap-4 flex-wrap mb-3">{['member.verified', 'opportunity.created', 'event.created'].map((ev) => <label key={ev} className="flex gap-2"><input type="checkbox" checked={hook.events.includes(ev)} onChange={() => toggle(ev)} />{ev}</label>)}</div>
          <button className="btn btn-amber" disabled={!hook.events.length}>Add webhook</button>
        </form>
        {hooks.data?.map((h) => (
          <div key={h.id} className="py-3 border-b border-nest-100 last:border-0"><div className="flex gap-2 flex-wrap items-center"><b className="flex-1 break-all">{h.url}</b><button className="btn btn-ghost btn-sm" onClick={() => test(h.id)}>Send test</button><button className="btn btn-danger btn-sm" onClick={() => delHook(h.id)}>Delete</button></div>
            <p className="text-sm mt-1">{h.events.join(', ')} · secret <code className="select-all">{h.secret}</code></p>
            {h.id in testRes && <p className="text-sm font-bold mt-1">Receiver answered: {String(testRes[h.id])}</p>}</div>
        ))}
      </Section>
      <a className="btn btn-primary" href={`${API}/swagger-ui`} target="_blank" rel="noreferrer">Open the Swagger documentation ↗</a>
    </div>
  )
}
