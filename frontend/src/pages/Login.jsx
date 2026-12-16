import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { API, api } from '../api'
import { useAuth } from '../auth'
import { ErrorBox, Field, Spinner } from '../components/ui'

const DEMO = import.meta.env.VITE_DEMO_LOGIN === '1'

export function Login() {
  const { user, acceptLogin } = useAuth()
  const nav = useNavigate()
  const [email, setEmail] = useState('demo@nestwork.test')
  const [error, setError] = useState(null)
  const [challenge, setChallenge] = useState(null)
  useEffect(() => { if (user) nav('/dashboard', { replace: true }) }, [user, nav])

  const demo = async (e) => {
    e.preventDefault(); setError(null)
    try {
      const { ticket } = await api('/auth/dev-login', { method: 'POST', body: { email }, auth: false })
      const res = await api('/auth/exchange', { method: 'POST', body: { ticket }, auth: false })
      const ch = await acceptLogin(res); if (ch) setChallenge(ch)
    } catch (err) { setError(err) }
  }
  if (challenge) return <TwoFactorStep challenge={challenge} />
  return (
    <div className="max-w-md mx-auto card text-center !p-8">
      <div className="text-5xl" aria-hidden>🪺</div>
      <h1 className="text-3xl font-extrabold mt-2">Welcome to your nest</h1>
      <p className="mt-2 mb-6">Sign in with Google. If you turned on two-factor authentication, you'll also type a code from your authenticator app.</p>
      <a className="btn btn-primary w-full text-lg" href={`${API}/api/v1/auth/google/login`}>
        <svg width="20" height="20" viewBox="0 0 48 48" aria-hidden><path fill="#fff" d="M44.5 20H24v8.5h11.8C34.7 33.9 30.1 37 24 37c-7.2 0-13-5.8-13-13s5.8-13 13-13c3.1 0 5.9 1.1 8.1 2.9l6.4-6.4C34.6 4.1 29.6 2 24 2 11.8 2 2 11.8 2 24s9.8 22 22 22c11 0 21-8 21-22 0-1.3-.2-2.7-.5-4z"/></svg>
        Sign in with Google
      </a>
      {DEMO && (
        <form onSubmit={demo} className="mt-8 pt-6 border-t border-nest-200 text-left">
          <p className="chip chip-amber mb-2">Demo mode</p>
          <Field label="Demo sign-in (no Google needed)" hint="Seeded users: demo@nestwork.test, demo2@nestwork.test"><input className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></Field>
          <button className="btn btn-amber w-full">Continue as demo user</button>
        </form>
      )}
      <div className="mt-4 text-left"><ErrorBox error={error} /></div>
    </div>
  )
}

function TwoFactorStep({ challenge }) {
  const { acceptLogin } = useAuth()
  const nav = useNavigate()
  const [code, setCode] = useState('')
  const [error, setError] = useState(null)
  const submit = async (e) => {
    e.preventDefault(); setError(null)
    try {
      const res = await api('/auth/2fa/verify', { method: 'POST', auth: false, body: { temp_token: challenge.temp_token, code } })
      await acceptLogin(res); nav('/dashboard', { replace: true })
    } catch (err) { setError(err) }
  }
  return (
    <form onSubmit={submit} className="max-w-md mx-auto card text-center !p-8">
      <div className="text-5xl" aria-hidden>📱</div>
      <h1 className="text-3xl font-extrabold mt-2">Second step</h1>
      <p className="my-3">Open your authenticator app and type the 6-digit code for Nestwork. Lost your phone? Use one of your backup codes.</p>
      <input className="input text-center text-3xl tracking-[.4em] font-bold" inputMode="numeric" autoComplete="one-time-code" autoFocus
        aria-label="Verification code" value={code} onChange={(e) => setCode(e.target.value)} placeholder="000000" />
      <div className="my-3"><ErrorBox error={error} /></div>
      <button className="btn btn-primary w-full" disabled={!code}>Verify</button>
    </form>
  )
}

export function AuthCallback() {
  const [params] = useSearchParams()
  const { acceptLogin } = useAuth()
  const nav = useNavigate()
  const [challenge, setChallenge] = useState(null)
  const [error, setError] = useState(null)
  const done = useRef(false)
  useEffect(() => {
    if (done.current) return; done.current = true
    const ticket = params.get('ticket')
    if (!ticket) { setError(new Error('No ticket in the URL.')); return }
    api('/auth/exchange', { method: 'POST', body: { ticket }, auth: false })
      .then(acceptLogin).then((ch) => ch ? setChallenge(ch) : nav('/dashboard', { replace: true }))
      .catch(setError)
  }, [params, acceptLogin, nav])
  if (challenge) return <TwoFactorStep challenge={challenge} />
  return error ? <div className="max-w-md mx-auto"><ErrorBox error={error} /></div> : <Spinner label="Signing you in…" />
}
