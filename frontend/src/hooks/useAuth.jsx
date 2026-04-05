import { useState, useEffect, createContext, useContext } from 'react'
import { getMe } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('token')
    if (token) {
      getMe()
        .then((res) => {
          const d = res.data
          setUser({
            access_token: token,
            role: d.role || localStorage.getItem('role'),
            user_id: d.id || d.user_id || localStorage.getItem('user_id'),
            username: d.username || localStorage.getItem('username'),
            email: d.email || localStorage.getItem('email'),
          })
        })
        .catch(() => localStorage.clear())
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [])

  const login = (tokenData) => {
    localStorage.setItem('token', tokenData.access_token)
    localStorage.setItem('role', tokenData.role)
    localStorage.setItem('user_id', tokenData.user_id)
    localStorage.setItem('username', tokenData.username)
    localStorage.setItem('email', tokenData.email || '')
    setUser({
      access_token: tokenData.access_token,
      role: tokenData.role,
      user_id: tokenData.user_id,
      username: tokenData.username,
      email: tokenData.email || '',
    })
  }

  const logout = () => {
    localStorage.clear()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
