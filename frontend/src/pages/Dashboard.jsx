import React, { useEffect, useState, useMemo } from 'react'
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

// Category tree sidebar component
function CategoryFilter({ tree, selectedCat, onSelect }) {
  const [expanded, setExpanded] = useState({})

  const toggle = (slug) => setExpanded(prev => ({ ...prev, [slug]: !prev[slug] }))

  return (
    <div>
      <div style={{ fontSize: 10, fontWeight: 700, color: '#9CA3AF', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 8 }}>
        Catégorie
      </div>
      {/* All */}
      <div
        onClick={() => onSelect('')}
        style={{
          padding: '6px 8px', borderRadius: 6, cursor: 'pointer', fontSize: 12, fontWeight: selectedCat === '' ? 700 : 400,
          color: selectedCat === '' ? '#1BA94C' : '#374151',
          background: selectedCat === '' ? '#F0FDF4' : 'transparent',
          marginBottom: 2,
        }}
      >
        Toutes les catégories
      </div>
      {tree.map(cat => (
        <div key={cat.slug}>
          {/* Main cat */}
          <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
            <div
              onClick={() => { onSelect(cat.slug); toggle(cat.slug) }}
              style={{
                flex: 1, display: 'flex', alignItems: 'center', gap: 6,
                padding: '6px 8px', borderRadius: 6, cursor: 'pointer', fontSize: 12,
                fontWeight: selectedCat === cat.slug ? 700 : 500,
                color: selectedCat === cat.slug ? '#1BA94C' : '#374151',
                background: selectedCat === cat.slug ? '#F0FDF4' : 'transparent',
                marginBottom: 2,
              }}
            >
              <span>{cat.icon}</span>
              <span style={{ flex: 1 }}>{cat.label}</span>
              {cat.subcategories?.length > 0 && (
                <span style={{
                  fontSize: 9, color: '#bbb',
                  transform: expanded[cat.slug] ? 'rotate(90deg)' : '',
                  transition: '.15s', display: 'inline-block',
                }}
                  onClick={e => { e.stopPropagation(); toggle(cat.slug) }}
                >▶</span>
              )}
            </div>
          </div>
          {/* Subcategories */}
          {expanded[cat.slug] && cat.subcategories?.map(sub => (
            <div
              key={sub.slug}
              onClick={() => onSelect(sub.slug)}
              style={{
                padding: '5px 8px 5px 24px', borderRadius: 6, cursor: 'pointer', fontSize: 11,
                display: 'flex', alignItems: 'center', gap: 5, marginBottom: 1,
                fontWeight: selectedCat === sub.slug ? 700 : 400,
                color: selectedCat === sub.slug ? '#1BA94C' : '#6B7280',
                background: selectedCat === sub.slug ? '#F0FDF4' : 'transparent',
              }}
            >
              <span>{sub.icon}</span>
              <span>{sub.label}</span>
            </div>
          ))}
        </div>
      ))}
    </div>
  )
}

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [products, setProducts] = useState([])
  const [tree, setTree] = useState([])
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
        setTree(Array.isArray(catRes.data) ? catRes.data : [])
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  // Build a flat slug→keyword map for filtering
  const slugKeywords = useMemo(() => {
    const map = {}
    tree.forEach(cat => {
      map[cat.slug] = cat.keyword || cat.label
      ;(cat.subcategories || []).forEach(sub => {
        map[sub.slug] = sub.keyword || sub.label
      })
    })
    return map
  }, [tree])

  const grades = ['K', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']

  const filtered = useMemo(() => {
    return products.filter(p => {
      if (filterCat) {
        const kw = (slugKeywords[filterCat] || filterCat).split(' ')[0].toLowerCase()
        const pcat = (p.category || '').toLowerCase()
        const pkw = (p.keyword_searched || '').toLowerCase()
        if (!pcat.includes(kw) && !pkw.includes(kw)) return false
      }
      if (filterGrade && !(p.grade_level || '').includes(filterGrade)) return false
      if (filterMomentum && p.momentum_status !== filterMomentum) return false
      if (filterBadge && !(p.store_badge || '').includes(filterBadge)) return false
      if (p.price < filterPriceMin || p.price > filterPriceMax) return false
      if ((p.final_opportunity_score || p.opportunity_score || 0) < filterOppMin) return false
      return true
    })
  }, [products, filterCat, filterGrade, filterMomentum, filterBadge, filterPriceMin, filterPriceMax, filterOppMin, slugKeywords])

  const now = new Date().toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' })

  const resetFilters = () => {
    setFilterCat(''); setFilterGrade(''); setFilterMomentum('')
    setFilterBadge(''); setFilterPriceMin(0); setFilterPriceMax(50); setFilterOppMin(0)
  }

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

      {/* Main layout: left filters + right table */}
      <div style={{ display: 'flex', gap: 20, alignItems: 'flex-start' }}>

        {/* ── LEFT FILTER PANEL ── */}
        <div style={{
          width: 220, flexShrink: 0,
          background: '#fff', border: '1px solid #E5E7EB', borderRadius: 12,
          padding: '16px 14px',
          position: 'sticky', top: 20,
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <div style={{ fontWeight: 700, fontSize: 14, color: '#374151' }}>🔧 Filtres</div>
            <button onClick={resetFilters} style={{
              fontSize: 11, color: '#9CA3AF', background: 'none', border: 'none',
              cursor: 'pointer', textDecoration: 'underline',
            }}>Réinitialiser</button>
          </div>

          {/* Category tree */}
          <div style={{ marginBottom: 20, borderBottom: '1px solid #F3F4F6', paddingBottom: 16 }}>
            <CategoryFilter tree={tree} selectedCat={filterCat} onSelect={setFilterCat} />
          </div>

          {/* Grade */}
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 10, fontWeight: 700, color: '#9CA3AF', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 8 }}>
              Grade Level
            </div>
            <select value={filterGrade} onChange={e => setFilterGrade(e.target.value)}
              style={{ width: '100%', padding: '6px 8px', borderRadius: 6, border: '1px solid #E5E7EB', fontSize: 12 }}>
              <option value="">Tous</option>
              {grades.map(g => <option key={g} value={g}>Grade {g}</option>)}
            </select>
          </div>

          {/* Momentum */}
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 10, fontWeight: 700, color: '#9CA3AF', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 8 }}>
              Momentum
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
              {MOMENTUM_OPTIONS.map(opt => (
                <label key={opt.value} style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer', fontSize: 12 }}>
                  <input type="radio" name="momentum" checked={filterMomentum === opt.value}
                    onChange={() => setFilterMomentum(opt.value)} />
                  {opt.label}
                </label>
              ))}
            </div>
          </div>

          {/* Store badge */}
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 10, fontWeight: 700, color: '#9CA3AF', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 8 }}>
              Store
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
              {BADGE_OPTIONS.map(opt => (
                <label key={opt.value} style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer', fontSize: 12 }}>
                  <input type="radio" name="badge" checked={filterBadge === opt.value}
                    onChange={() => setFilterBadge(opt.value)} />
                  {opt.label}
                </label>
              ))}
            </div>
          </div>

          {/* Prix */}
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 10, fontWeight: 700, color: '#9CA3AF', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 8 }}>
              Prix : ${filterPriceMin} – ${filterPriceMax}
            </div>
            <input type="range" min={0} max={50} value={filterPriceMin}
              onChange={e => setFilterPriceMin(Number(e.target.value))}
              style={{ width: '100%', marginBottom: 4 }} />
            <input type="range" min={0} max={50} value={filterPriceMax}
              onChange={e => setFilterPriceMax(Number(e.target.value))}
              style={{ width: '100%' }} />
          </div>

          {/* Score opportunité */}
          <div>
            <div style={{ fontSize: 10, fontWeight: 700, color: '#9CA3AF', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 8 }}>
              Opportunité min : {filterOppMin}
            </div>
            <input type="range" min={0} max={100} value={filterOppMin}
              onChange={e => setFilterOppMin(Number(e.target.value))}
              style={{ width: '100%' }} />
          </div>
        </div>

        {/* ── RIGHT TABLE ── */}
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ background: '#fff', border: '1px solid #E5E7EB', borderRadius: 12, padding: 16 }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
              <div style={{ fontWeight: 700, fontSize: 16 }}>
                🔥 Top produits TPT — triés par Score Opportunité
              </div>
              <div style={{ fontSize: 13, color: '#6B7280' }}>
                {filtered.length} produit{filtered.length !== 1 ? 's' : ''}
                {filterCat && <span style={{ color: '#1BA94C', marginLeft: 8 }}>· {filterCat.replace(/-/g, ' ')}</span>}
              </div>
            </div>
            <ProductTable products={filtered} loading={loading} />
          </div>
        </div>
      </div>
    </div>
  )
}
