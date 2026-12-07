import React, { useState } from 'react'
import { useAuth } from '../AuthContext'
import { useNavigate } from 'react-router-dom'

export default function Login() {
  const { signInWithEmail, signUpWithEmail, signInWithGoogle, user } = useAuth()
  const navigate = useNavigate()
  const [mode, setMode] = useState('login') // 'login' | 'signup'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  if (user) {
    navigate('/dashboard')
    return null
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setMessage('')
    setLoading(true)

    if (mode === 'login') {
      const { error } = await signInWithEmail(email, password)
      if (error) setError(error.message)
      else navigate('/dashboard')
    } else {
      const { error } = await signUpWithEmail(email, password)
      if (error) setError(error.message)
      else setMessage('Vérifiez votre email pour confirmer votre compte.')
    }
    setLoading(false)
  }

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        {/* Logo */}
        <div style={styles.logo}>
          <span style={styles.logoEmoji}>📊</span>
          <div style={styles.logoText}>TPT Analyser</div>
          <div style={styles.logoSub}>Market Intelligence</div>
        </div>

        <h2 style={styles.title}>
          {mode === 'login' ? 'Connexion' : 'Créer un compte'}
        </h2>

        {/* Google */}
        <button style={styles.googleBtn} onClick={signInWithGoogle}>
          <svg width="18" height="18" viewBox="0 0 48 48" style={{ marginRight: 10 }}>
            <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
            <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>
            <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>
            <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
          </svg>
          Continuer avec Google
        </button>

        <div style={styles.divider}>
          <span style={styles.dividerLine} />
          <span style={styles.dividerText}>ou</span>
          <span style={styles.dividerLine} />
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit}>
          <div style={styles.field}>
            <label style={styles.label}>Email</label>
            <input
              type="email"
              value={email}
              onChange={e => setEmail(e.target.value)}
              placeholder="votre@email.com"
              required
              style={styles.input}
            />
          </div>
          <div style={styles.field}>
            <label style={styles.label}>Mot de passe</label>
            <input
              type="password"
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              minLength={6}
              style={styles.input}
            />
          </div>

          {error && <div style={styles.error}>{error}</div>}
          {message && <div style={styles.success}>{message}</div>}

          <button type="submit" style={styles.submitBtn} disabled={loading}>
            {loading ? 'Chargement...' : mode === 'login' ? 'Se connecter' : "S'inscrire"}
          </button>
        </form>

        <div style={styles.switchMode}>
          {mode === 'login' ? (
            <>Pas encore de compte ? <span style={styles.link} onClick={() => setMode('signup')}>S'inscrire</span></>
          ) : (
            <>Déjà un compte ? <span style={styles.link} onClick={() => setMode('login')}>Se connecter</span></>
          )}
        </div>
      </div>
    </div>
  )
}

const styles = {
  page: {
    minHeight: '100vh',
    background: 'linear-gradient(135deg, #f0faf3 0%, #e8f5e9 100%)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 20,
  },
  card: {
    background: '#fff',
    borderRadius: 16,
    padding: '40px 36px',
    width: '100%',
    maxWidth: 420,
    boxShadow: '0 8px 32px rgba(0,0,0,0.10)',
  },
  logo: {
    textAlign: 'center',
    marginBottom: 28,
  },
  logoEmoji: { fontSize: 40 },
  logoText: { fontSize: 22, fontWeight: 700, color: '#1BA94C', marginTop: 6 },
  logoSub: { fontSize: 12, color: '#888', marginTop: 2 },
  title: { textAlign: 'center', fontSize: 20, fontWeight: 700, color: '#2D2D2D', marginBottom: 20 },
  googleBtn: {
    width: '100%',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    padding: '11px 16px',
    background: '#fff',
    border: '1.5px solid #E0E0E0',
    borderRadius: 8,
    fontSize: 14,
    fontWeight: 600,
    color: '#2D2D2D',
    cursor: 'pointer',
    marginBottom: 20,
  },
  divider: {
    display: 'flex',
    alignItems: 'center',
    gap: 10,
    marginBottom: 20,
  },
  dividerLine: { flex: 1, height: 1, background: '#E0E0E0', display: 'block' },
  dividerText: { fontSize: 12, color: '#999' },
  field: { marginBottom: 16 },
  label: { display: 'block', fontSize: 13, fontWeight: 600, color: '#444', marginBottom: 6 },
  input: {
    width: '100%',
    padding: '10px 12px',
    border: '1.5px solid #E0E0E0',
    borderRadius: 8,
    fontSize: 14,
    outline: 'none',
    boxSizing: 'border-box',
    transition: 'border-color 0.2s',
  },
  error: { background: '#FFF3F3', color: '#D32F2F', borderRadius: 6, padding: '8px 12px', fontSize: 13, marginBottom: 12 },
  success: { background: '#F0FAF3', color: '#1BA94C', borderRadius: 6, padding: '8px 12px', fontSize: 13, marginBottom: 12 },
  submitBtn: {
    width: '100%',
    padding: '12px',
    background: '#1BA94C',
    color: '#fff',
    border: 'none',
    borderRadius: 8,
    fontSize: 15,
    fontWeight: 700,
    cursor: 'pointer',
    marginTop: 4,
  },
  switchMode: { textAlign: 'center', marginTop: 20, fontSize: 13, color: '#666' },
  link: { color: '#1BA94C', fontWeight: 600, cursor: 'pointer' },
}
