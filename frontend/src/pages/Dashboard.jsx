import React, { useEffect, useState, useMemo } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import StatCard from '../components/StatCard.jsx'
import ProductTable from '../components/ProductTable.jsx'

const MOMENTUM_OPTIONS = [
  { value: '', label: 'Tous' },
  { value: 'exploding', label: '🔥 Explose' },
  { value: 'growing', label: '📈 Monte' },
  { value: 'stable', label: '➡️ Stable' },
  { value: 'declining', label: '📉 Déclin' },
]

const BADGE_OPTIONS = [
  { value: '', label: 'Tous' },
  { value: '👑', label: '👑 Dominant' },
  { value: '✅', label: '✅ Solide' },
  { value: '⚠️', label: '⚠️ Moyen' },
  { value: '🌱', label: '🌱 Débutant' },
]

export default function Dashboard() {
  const navigate = useNavigate()
  const [stats, setStats] = useState(null)
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [loading, setLoading] = useState(true)

  // Filters
  const [filterCat, setFilterCat] = useState('')
  const [filterGrade, setFilterGrade] = useState('')
  const [filterMomentum, setFilterMomentum] = useState('')
  const [filterBadge, setFilterBadge] = useState('')
  const [filterPriceMin, setFilterPriceMin] = useState(0)
  const [filterPriceMax, setFilterPriceMax] = useState(50)
  const [filterOppMin, setFilterOppMin] = useState(0)

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      try {
        const [statsRes, prodRes, catRes] = await Promise.all([
          axios.get('/api/stats').catch(() => ({ data: {} })),
          axios.get('/api/top50?sort_by=final_opportunity_score&limit=300').catch(() => ({ data: [] })),
          axios.get('/api/categories').catch(() => ({ data: [] })),
        ])
        setStats(statsRes.data)
        setProducts(Array.isArray(prodRes.data) ? prodRes.data : [])
        setCategories(Array.isArray(catRes.data) ? catRes.data : [])
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const grades = ['K', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']
  const catNames = useMemo(() => [...new Set(categories.map(c => c.name || c.category || c.slug).filter(Boolean))], [categories])

  const filtered = useMemo(() => {
    return products.filter(p => {
      if (filterCat && !(p.category || '').toLowerCase().includes(filterCat.toLowerCase())) return false
      if (filterGrade && !(p.grade_level || '').includes(filterGrade)) return false
      if (filterMomentum && p.momentum_status !== filterMomentum) return false
      if (filterBadge && !(p.store_badge || '').includes(filterBadge)) return false
      if (p.price < filterPriceMin || p.price > filterPriceMax) return false
      if ((p.final_opportunity_score || p.opportunity_score || 0) < filterOppMin) return false
      return true
    })
  }, [products, filterCat, filterGrade, filterMomentum, filterBadge, filterPriceMin, filterPriceMax, filterOppMin])

  const now = new Date().toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' })

  return (
    <div>
      {/* Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #1BA94C 0%, #0D7A35 100%)',
        borderRadius: 12, padding: '20px 28px', color: '#fff',
        marginBottom: 20, display: 'flex', alignItems: 'center', justifyContent: 'space-between',
      }}>
        <div>
          <div style={{ fontSize: 20, fontWeight: 700 }}>🔥 Top produits TPT — Mis à jour ce matin</div>
          <div style={{ fontSize: 13, opacity: 0.85, marginTop: 4, textTransform: 'capitalize' }}>{now}</div>
        </div>
        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: 32, fontWeight: 700 }}>{stats?.total_products?.toLocaleString() || '—'}</div>
          <div style={{ fontSize: 12, opacity: 0.8 }}>Produits analysés</div>
        </div>
      </div>

      {/* Stats */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 20 }}>
        <StatCard label="Produits analysés" value={loading ? '…' : (stats?.total_products || 0).toLocaleString()} icon="📊" sub="En base de données" accent="#1BA94C" />
        <StatCard label="Trending aujourd'hui" value={loading ? '…' : (stats?.trending_count || 0)} icon="🔥" sub="Momentum élevé" accent="#E8463A" />
        <StatCard label="Top revenue / mois" value={loading ? '…' : `$${(stats?.top_revenue || 0).toFixed(0)}`} icon="💰" sub="Meilleur produit" accent="#FF8F00" />
        <StatCard label="Meilleure catégorie" value={loading ? '…' : (stats?.best_category || 'Math')} icon="📚" sub={`Score moy: ${stats?.avg_optim_score || 0}/100`} accent="#0D7A35" />
      </div>

      {/* Filters */}
      <div style={{
        background: '#fff', border: '1px solid #e5e7eb', borderRadius: 12,
        padding: '16px 20px', marginBottom: 20,
      }}>
        <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 12, color: '#374151' }}>
          Filtres
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, alignItems: 'flex-end' }}>

          {/* Catégorie */}
          <div>
            <div style={{ fontSize: 11, color: '#6b7280', marginBottom: 4 }}>Catégorie</div>
            <select value={filterCat} onChange={e => setFilterCat(e.target.value)}
              style={{ padding: '6px 10px', borderRadius: 6, border: '1px solid #d1d5db', fontSize: 13 }}>
              <option value="">Toutes</option>
              {catNames.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>

          {/* Grade */}
          <div>
            <div style={{ fontSize: 11, color: '#6b7280', marginBottom: 4 }}>Grade</div>
            <select value={filterGrade} onChange={e => setFilterGrade(e.target.value)}
              style={{ padding: '6px 10px', borderRadius: 6, border: '1px solid #d1d5db', fontSize: 13 }}>
              <option value="">Tous</option>
              {grades.map(g => <option key={g} value={g}>Grade {g}</option>)}
            </select>
          </div>

          {/* Momentum */}
          <div>
            <div style={{ fontSize: 11, color: '#6b7280', marginBottom: 4 }}>Momentum</div>
            <div style={{ display: 'flex', gap: 6 }}>
              {MOMENTUM_OPTIONS.map(opt => (
                <button key={opt.value} onClick={() => setFilterMomentum(opt.value)}
                  style={{
                    padding: '5px 10px', borderRadius: 20, fontSize: 12, cursor: 'pointer',
                    border: filterMomentum === opt.value ? '2px solid #1BA94C' : '1px solid #d1d5db',
                    background: filterMomentum === opt.value ? '#e8f5e9' : '#fff',
                    color: filterMomentum === opt.value ? '#1BA94C' : '#374151',
                    fontWeight: filterMomentum === opt.value ? 700 : 400,
                  }}>
                  {opt.label}
                </button>
              ))}
            </div>
          </div>

          {/* Store badge */}
          <div>
            <div style={{ fontSize: 11, color: '#6b7280', marginBottom: 4 }}>Store</div>
            <div style={{ display: 'flex', gap: 6 }}>
              {BADGE_OPTIONS.map(opt => (
                <button key={opt.value} onClick={() => setFilterBadge(opt.value)}
                  style={{
                    padding: '5px 10px', borderRadius: 20, fontSize: 12, cursor: 'pointer',
                    border: filterBadge === opt.value ? '2px solid #1BA94C' : '1px solid #d1d5db',
                    background: filterBadge === opt.value ? '#e8f5e9' : '#fff',
                    color: filterBadge === opt.value ? '#1BA94C' : '#374151',
                    fontWeight: filterBadge === opt.value ? 700 : 400,
                  }}>
                  {opt.label}
                </button>
              ))}
            </div>
          </div>

          {/* Prix */}
          <div>
            <div style={{ fontSize: 11, color: '#6b7280', marginBottom: 4 }}>
              Prix : ${filterPriceMin} – ${filterPriceMax}
            </div>
            <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
              <input type="range" min={0} max={50} value={filterPriceMin}
                onChange={e => setFilterPriceMin(Number(e.target.value))}
                style={{ width: 80 }} />
              <input type="range" min={0} max={50} value={filterPriceMax}
                onChange={e => setFilterPriceMax(Number(e.target.value))}
                style={{ width: 80 }} />
            </div>
          </div>

          {/* Score opportunité min */}
          <div>
            <div style={{ fontSize: 11, color: '#6b7280', marginBottom: 4 }}>
              Opportunité min : {filterOppMin}
            </div>
            <input type="range" min={0} max={100} value={filterOppMin}
              onChange={e => setFilterOppMin(Number(e.target.value))}
              style={{ width: 120 }} />
          </div>

          {/* Reset */}
          <button onClick={() => { setFilterCat(''); setFilterGrade(''); setFilterMomentum(''); setFilterBadge(''); setFilterPriceMin(0); setFilterPriceMax(50); setFilterOppMin(0) }}
            style={{ padding: '7px 14px', borderRadius: 6, border: '1px solid #d1d5db', background: '#f9fafb', fontSize: 12, cursor: 'pointer', color: '#6b7280' }}>
            Réinitialiser
          </button>
        </div>
      </div>

      {/* Top 300 Table */}
      <div style={{ background: '#fff', border: '1px solid #e5e7eb', borderRadius: 12, padding: 16 }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
          <div style={{ fontWeight: 700, fontSize: 16 }}>
            🔥 Top produits TPT — triés par Score Opportunité
          </div>
          <div style={{ fontSize: 13, color: '#6b7280' }}>
            {filtered.length} produit{filtered.length > 1 ? 's' : ''}
          </div>
        </div>
        <ProductTable products={filtered} loading={loading} />
      </div>
    </div>
  )
}
