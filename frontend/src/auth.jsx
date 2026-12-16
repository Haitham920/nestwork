import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api, tokens } from './api'

const Ctx = createContext(null)
export const useAuth = () => useContext(Ctx)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)

  const load = useCallback(async () => {
    if (!tokens.access) { setUser(null); setReady(true); return }
    try { setUser(await api('/me')) } catch { setUser(null) }
    setReady(true)
  }, [])
  useEffect(() => { load() }, [load])

  const logout = async () => {
    try { if (tokens.refresh) await api('/auth/logout', { method: 'POST', body: { refresh_token: tokens.refresh }, auth: false }) } catch { /* ignore */ }
    tokens.clear(); setUser(null)
  }
  // result of /auth/exchange: either tokens, or a 2FA challenge
  const acceptLogin = async (res) => {
    if (res.two_factor_required) return res
    tokens.set(res); await load(); return null
  }
  return <Ctx.Provider value={{ user, ready, reload: load, logout, acceptLogin, setUser }}>{children}</Ctx.Provider>
}
