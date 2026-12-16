import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'
import { Avatar } from './ui'

export const Logo = ({ className = '' }) => (
  <span className={`font-display font-extrabold text-2xl tracking-tight ${className}`}>
    <span aria-hidden>🪺</span> Nest<span className="text-nest-500">work</span>
  </span>
)

export default function Layout() {
  const { user, logout } = useAuth()
  const nav = useNavigate()
  const link = ({ isActive }) => `px-3 py-1.5 rounded-full font-bold ${isActive ? 'bg-moss-700 text-white' : 'text-moss-700 hover:bg-moss-50'}`
  return (
    <div className="min-h-screen flex flex-col">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:p-3 focus:bg-white">Skip to content</a>
      <header className="bg-white/80 backdrop-blur border-b border-nest-200 sticky top-0 z-40">
        <div className="max-w-6xl mx-auto px-4 py-3 flex items-center gap-4 flex-wrap">
          <Link to={user ? '/dashboard' : '/'}><Logo /></Link>
          <nav className="flex gap-1 items-center ml-2" aria-label="Main">
            {user && <><NavLink to="/dashboard" className={link}>Dashboard</NavLink><NavLink to="/communities" className={link}>Communities</NavLink></>}
            <a className="px-3 py-1.5 rounded-full font-bold text-moss-700 hover:bg-moss-50" href={`${import.meta.env.VITE_API_URL || 'http://localhost:5001'}/swagger-ui`} target="_blank" rel="noreferrer">API docs ↗</a>
          </nav>
          <div className="ml-auto flex items-center gap-3">
            {user ? (
              <>
                <Link to="/profile" className="flex items-center gap-2 font-bold text-moss-700"><Avatar user={user} size={34} /><span className="hidden sm:inline">{user.full_name}</span></Link>
                <button className="btn btn-ghost btn-sm" onClick={async () => { await logout(); nav('/') }}>Sign out</button>
              </>
            ) : <Link to="/login" className="btn btn-primary btn-sm">Sign in</Link>}
          </div>
        </div>
      </header>
      <main id="main" className="flex-1 max-w-6xl w-full mx-auto px-4 py-8"><Outlet /></main>
      <footer className="text-center text-sm text-moss-700/70 py-6">Nestwork · Release 0 · Every community deserves a Nestwork. Demo data is fictional. · <Link to="/privacy" className="underline hover:text-moss-700">Privacy policy</Link></footer>
    </div>
  )
}
