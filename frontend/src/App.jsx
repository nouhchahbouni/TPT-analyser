import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './AuthContext'
import Layout from './components/Layout.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Search from './pages/Search.jsx'
import Stores from './pages/Stores.jsx'
import Categories from './pages/Categories.jsx'
import Saved from './pages/Saved.jsx'
import Login from './pages/Login.jsx'
import Top50 from './pages/Top50.jsx'
import Landing from './pages/Landing.jsx'
import Pricing from './pages/Pricing.jsx'

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '100vh' }}>
      <div style={{ color: '#1BA94C', fontSize: 16 }}>Chargement...</div>
    </div>
  )
  if (!user) return <Navigate to="/login" replace />
  return children
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/*" element={
        <ProtectedRoute>
          <Layout>
            <Routes>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/top50" element={<Top50 />} />
              <Route path="/search" element={<Search />} />
              <Route path="/stores" element={<Stores />} />
              <Route path="/categories" element={<Categories />} />
              <Route path="/saved" element={<Saved />} />
              <Route path="/pricing" element={<Pricing />} />
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
          </Layout>
        </ProtectedRoute>
      } />
    </Routes>
  )
}
