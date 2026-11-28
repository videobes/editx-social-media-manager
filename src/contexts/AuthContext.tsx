import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import axios from 'axios'

interface User {
  id: number
  name: string
  email: string
  plan: string
  is_general_admin?: boolean
}

interface AuthContextType {
  user: User | null
  loading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<{ success: boolean; error?: string; isGeneralAdmin?: boolean }>
  register: (name: string, email: string, password: string) => Promise<{ success: boolean; error?: string }>
  logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

// Configurar axios
const API_BASE_URL = '/api'
axios.defaults.baseURL = API_BASE_URL

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth deve ser usado dentro de um AuthProvider')
  }
  return context
}

interface AuthProviderProps {
  children: ReactNode
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'))

  // Configurar interceptor do axios para incluir token
  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
    } else {
      delete axios.defaults.headers.common['Authorization']
    }
  }, [token])

  useEffect(() => {
    const controller = new AbortController()
    if (!token) {
      setLoading(false)
      return () => controller.abort()
    }
    axios.get('/me', { signal: controller.signal })
      .then(({ data }) => setUser(data.user))
      .catch(() => {
        if (controller.signal.aborted) return
        localStorage.removeItem('token')
        setToken(null)
        setUser(null)
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })
    return () => controller.abort()
  }, [token])

  const login = async (email: string, password: string) => {
    try {
      const response = await axios.post('/login', { email, password })
      const { access_token, user } = response.data
      
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
      setToken(access_token)
      setUser(user)
      localStorage.setItem('token', access_token)
      
      return { success: true, isGeneralAdmin: user.is_general_admin === true }
    } catch (error: any) {
      return { 
        success: false, 
        error: error.response?.data?.error || 'Erro ao fazer login' 
      }
    }
  }

  const register = async (name: string, email: string, password: string) => {
    try {
      await axios.post('/register', { name, email, password })
      return { success: true }
    } catch (error: any) {
      return { 
        success: false, 
        error: error.response?.data?.error || 'Erro ao criar conta' 
      }
    }
  }

  const logout = () => {
    delete axios.defaults.headers.common['Authorization']
    setToken(null)
    setUser(null)
    localStorage.removeItem('token')
  }

  const value: AuthContextType = {
    user,
    loading,
    isAuthenticated: !!user,
    login,
    register,
    logout
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}
