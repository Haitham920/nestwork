import { Navigate, Route, Routes, useLocation } from 'react-router-dom'
import Layout from './components/Layout'
import { Spinner } from './components/ui'
import { useAuth } from './auth'
import Landing from './pages/Landing'
import { AuthCallback, Login } from './pages/Login'
import Dashboard from './pages/Dashboard'
import Communities from './pages/Communities'
import CommunitySpace from './pages/CommunitySpace'
import Profile from './pages/Profile'
import Privacy from './pages/Privacy'

function Private({ children }) {
  const { user, ready } = useAuth()
  const loc = useLocation()
  if (!ready) return <Spinner />
  return user ? children : <Navigate to="/login" state={{ from: loc.pathname }} replace />
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/auth/callback" element={<AuthCallback />} />
        <Route path="/privacy" element={<Privacy />} />
        <Route path="/dashboard" element={<Private><Dashboard /></Private>} />
        <Route path="/communities" element={<Private><Communities /></Private>} />
        <Route path="/c/:slug/*" element={<Private><CommunitySpace /></Private>} />
        <Route path="/profile" element={<Private><Profile /></Private>} />
        <Route path="/u/:id" element={<Private><Profile /></Private>} />
        <Route path="*" element={<div className="card text-center"><h1 className="text-3xl font-extrabold">Lost in the woods</h1><p>This page doesn't exist.</p></div>} />
      </Route>
    </Routes>
  )
}
