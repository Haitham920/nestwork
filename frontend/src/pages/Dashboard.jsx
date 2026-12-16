import { Link } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Empty, ErrorBox, Spinner, fmtDateTime, useAsync } from '../components/ui'

export default function Dashboard() {
  const { user } = useAuth()
  const comms = useAsync(() => api('/me/communities'))
  const ments = useAsync(() => api('/me/mentorships'))
  const verified = (comms.data?.items || []).filter((c) => c.my_status === 'verified')
  const events = useAsync(async () => {
    const lists = await Promise.all(verified.map((c) => api(`/communities/${c.slug}/events`).then((p) => p.items.map((e) => ({ ...e, community: c.name, slug: c.slug })))))
    return lists.flat().filter((e) => new Date(e.starts_at) > new Date()).sort((a, b) => new Date(a.starts_at) - new Date(b.starts_at)).slice(0, 5)
  }, [comms.data])

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-4xl font-extrabold">Hello, {user.full_name.split(' ')[0]} 👋</h1>
        <p className="mt-1">One account, many nests. Here is what's happening.</p>
      </div>
      {!user.two_factor_enabled && (
        <div className="card bg-nest-100 flex flex-wrap items-center justify-between gap-3">
          <span><b>Secure your account.</b> Turn on two-factor authentication with an authenticator app.</span>
          <Link to="/profile#security" className="btn btn-amber btn-sm">Set up 2FA</Link>
        </div>
      )}
      <section>
        <div className="flex justify-between items-center mb-3"><h2 className="text-2xl font-bold">My communities</h2><Link to="/communities" className="btn btn-ghost btn-sm">Find or create one</Link></div>
        {comms.loading ? <Spinner /> : <ErrorBox error={comms.error} retry={comms.reload} />}
        {comms.data && (comms.data.items.length === 0 ? <div className="card"><Empty title="No nest yet">Create a community or join one with an invite code.</Empty></div> : (
          <div className="grid md:grid-cols-3 gap-4">
            {comms.data.items.map((c) => (
              <Link key={c.id} to={`/c/${c.slug}`} className="card hover:-translate-y-0.5 transition block">
                <div className="flex gap-2 mb-2 flex-wrap"><span className="chip">{c.type}</span><span className="chip chip-amber">{c.my_role}</span>{c.my_status !== 'verified' && <span className="chip bg-red-50 text-red-700">{c.my_status}</span>}</div>
                <h3 className="text-xl font-bold leading-tight">{c.name}</h3>
                <p className="text-sm mt-1 opacity-80">{c.member_count} members</p>
              </Link>
            ))}
          </div>
        ))}
      </section>
      <div className="grid md:grid-cols-2 gap-6">
        <section className="card">
          <h2 className="text-2xl font-bold mb-3">Upcoming events</h2>
          {events.loading ? <Spinner /> : events.data?.length ? events.data.map((e) => (
            <Link key={e.id} to={`/c/${e.slug}/events`} className="block py-2 border-b border-nest-100 last:border-0"><b>{e.title}</b><br /><span className="text-sm opacity-80">{fmtDateTime(e.starts_at)} · {e.community}</span></Link>
          )) : <Empty emoji="📅" title="Nothing scheduled" />}
        </section>
        <section className="card">
          <h2 className="text-2xl font-bold mb-3">My mentorships</h2>
          {ments.loading ? <Spinner /> : ments.data && [...ments.data.as_mentor.map((m) => ({ ...m, role: 'mentor', other: m.mentee })), ...ments.data.as_mentee.map((m) => ({ ...m, role: 'mentee', other: m.mentor }))].map((m) => (
            <div key={m.id} className="py-2 border-b border-nest-100 last:border-0 flex justify-between gap-2">
              <span><b>{m.topic}</b><br /><span className="text-sm opacity-80">You are the {m.role} · with {m.other.full_name}</span></span><span className="chip h-fit">{m.status}</span>
            </div>
          ))}
          {ments.data && !ments.data.as_mentor.length && !ments.data.as_mentee.length && <Empty emoji="🎯" title="No mentorship yet">Find a mentor inside one of your communities.</Empty>}
        </section>
      </div>
    </div>
  )
}
