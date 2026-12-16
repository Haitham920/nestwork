import { Link } from 'react-router-dom'
import { useAuth } from '../auth'

const consumers = [
  ['🖥️', 'The Nestwork web app', 'Alumni and admins use this very site.'],
  ['🌐', "Your community's own website", 'Show job offers and events on your site with an API key. Get notified through HMAC-signed webhooks.'],
  ['🔌', 'Anything built later', 'Mobile apps, partner platforms, AI assistants. One open REST API.'],
]
const steps = [
  ['1', 'Create a community', 'A club, bootcamp, school class or NGO. Public or private.'],
  ['2', 'Invite & vouch', 'Share an invite code, or let two members vouch for newcomers.'],
  ['3', 'Connect', 'Directory, map, mentors, jobs and events, in one place.'],
]

export default function Landing() {
  const { user } = useAuth()
  return (
    <div className="space-y-16">
      <section className="grid md:grid-cols-2 gap-10 items-center pt-4">
        <div>
          <p className="chip chip-amber mb-4">Open · Free for small communities · Release 0</p>
          <h1 className="text-5xl md:text-6xl font-extrabold leading-[1.05]">Every community deserves a <span className="text-nest-500">Nestwork</span>.</h1>
          <p className="mt-5 text-lg max-w-lg">When people leave a club, a bootcamp or a volunteering programme, the connection dies and all that's left is a silent WhatsApp group. Nestwork is an open API that lets <b>any</b> small community run its own alumni network in minutes.</p>
          <div className="mt-7 flex gap-3 flex-wrap">
            <Link to={user ? '/communities' : '/login'} className="btn btn-primary text-lg">Create your community's Nestwork</Link>
            <Link to="/communities" className="btn btn-ghost text-lg">Browse communities</Link>
          </div>
        </div>
        <div className="relative" aria-hidden>
          <div className="card bg-gradient-to-br from-nest-100 to-white !p-8 rotate-1">
            <div className="text-8xl text-center">🪺</div>
            <div className="mt-4 flex flex-wrap gap-2 justify-center">
              {['Class of 2022', 'Spring bootcamp', 'Volunteers', 'Robotics club', 'Lycée 2021'].map((t) => <span key={t} className="chip">{t}</span>)}
            </div>
            <p className="text-center mt-4 font-display text-xl font-bold">one account · many nests</p>
          </div>
        </div>
      </section>

      <section>
        <h2 className="text-3xl font-extrabold mb-6">How a nest grows</h2>
        <div className="grid md:grid-cols-3 gap-5">
          {steps.map(([n, t, d]) => (
            <div key={n} className="card"><span className="size-9 rounded-full bg-nest-400 flex items-center justify-center font-extrabold mb-3">{n}</span><h3 className="text-xl font-bold">{t}</h3><p className="mt-1">{d}</p></div>
          ))}
        </div>
      </section>

      <section>
        <h2 className="text-3xl font-extrabold mb-2">An API first. Three kinds of consumers.</h2>
        <p className="mb-6 max-w-2xl">Existing alumni platforms (Hivebrite, Graduway, Almabase…) are paid, closed products built for big universities. Nestwork is open, free for small communities, and built to be plugged into.</p>
        <div className="grid md:grid-cols-3 gap-5">
          {consumers.map(([e, t, d]) => <div key={t} className="card"><div className="text-3xl" aria-hidden>{e}</div><h3 className="text-xl font-bold mt-2">{t}</h3><p className="mt-1">{d}</p></div>)}
        </div>
      </section>

      <section className="card bg-moss-700 !border-moss-900 text-white !p-8 grid md:grid-cols-4 gap-6 text-center">
        {[['🔐', 'Google sign-in + authenticator-app 2FA'], ['🤝', 'Trust by vouching'], ['🎯', 'Transparent mentor matching'], ['🗺️', 'Alumni world map']].map(([e, t]) => (
          <div key={t}><div className="text-3xl" aria-hidden>{e}</div><p className="font-bold mt-1">{t}</p></div>
        ))}
      </section>
    </div>
  )
}
