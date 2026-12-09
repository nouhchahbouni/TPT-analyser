import React, { useEffect, useState } from 'react'
import axios from 'axios'
import ProductTable from '../components/ProductTable.jsx'

export default function Categories() {
  const [tree, setTree] = useState([])
  const [expanded, setExpanded] = useState({})
  const [selectedSlug, setSelectedSlug] = useState(null)
  const [selectedLabel, setSelectedLabel] = useState('')
  const [selectedKeyword, setSelectedKeyword] = useState('')
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    axios.get('/api/categories').then(r => {
      setTree(r.data)
      // Auto-expand first category
      if (r.data.length > 0) setExpanded({ [r.data[0].slug]: true })
    }).catch(() => {})
  }, [])

  const toggleExpand = (slug) => {
    setExpanded(prev => ({ ...prev, [slug]: !prev[slug] }))
  }

  const selectItem = async (slug, label) => {
    setSelectedSlug(slug)
    setSelectedLabel(label)
    setLoading(true)
    setProducts([])
    try {
      const res = await axios.get(`/api/category/${slug}/products?limit=100`)
      setProducts(res.data)
    } catch {
      setProducts([])
    } finally {
      setLoading(false)
    }
  }

  const isActive = (slug) => selectedSlug === slug

  return (
    <div style={{ display: 'flex', gap: 0, minHeight: 'calc(100vh - 100px)' }}>

      {/* ── LEFT SIDEBAR ── */}
      <div style={{
        width: 240, flexShrink: 0,
        borderRight: '1px solid #E8E8E8',
        paddingRight: 0,
        overflowY: 'auto',
        maxHeight: 'calc(100vh - 120px)',
        position: 'sticky', top: 0,
      }}>
        <div style={{ padding: '0 12px 8px', fontSize: 11, fontWeight: 700, color: '#aaa', letterSpacing: 1, textTransform: 'uppercase', marginBottom: 4 }}>
          Catégories
        </div>
        {tree.map(cat => (
          <div key={cat.slug}>
            {/* Main category row */}
            <div
              onClick={() => { toggleExpand(cat.slug); selectItem(cat.slug, cat.label) }}
              style={{
                display: 'flex', alignItems: 'center', gap: 8,
                padding: '9px 12px', cursor: 'pointer',
                borderRadius: 8,
                background: isActive(cat.slug) ? '#F0FDF4' : 'transparent',
                color: isActive(cat.slug) ? '#1BA94C' : '#2D2D2D',
                fontWeight: isActive(cat.slug) ? 700 : 500,
                fontSize: 13,
                transition: 'all .1s',
              }}
            >
              <span style={{ fontSize: 16 }}>{cat.icon}</span>
              <span style={{ flex: 1 }}>{cat.label}</span>
              <span style={{ fontSize: 10, color: '#bbb', transform: expanded[cat.slug] ? 'rotate(90deg)' : '', transition: '.15s' }}>▶</span>
            </div>

            {/* Subcategories */}
            {expanded[cat.slug] && cat.subcategories?.map(sub => (
              <div
                key={sub.slug}
                onClick={() => selectItem(sub.slug, sub.label)}
                style={{
                  display: 'flex', alignItems: 'center', gap: 8,
                  padding: '7px 12px 7px 32px', cursor: 'pointer',
                  borderRadius: 8,
                  background: isActive(sub.slug) ? '#F0FDF4' : 'transparent',
                  color: isActive(sub.slug) ? '#1BA94C' : '#555',
                  fontWeight: isActive(sub.slug) ? 700 : 400,
                  fontSize: 12,
                  transition: 'all .1s',
                }}
              >
                <span style={{ fontSize: 13 }}>{sub.icon}</span>
                <span style={{ flex: 1 }}>{sub.label}</span>
                {sub.product_count > 0 && (
                  <span style={{ fontSize: 10, color: '#bbb' }}>{sub.product_count}</span>
                )}
              </div>
            ))}
          </div>
        ))}
      </div>

      {/* ── RIGHT CONTENT ── */}
      <div style={{ flex: 1, paddingLeft: 24, minWidth: 0 }}>
        {!selectedSlug && (
          <div style={{ textAlign: 'center', paddingTop: 80, color: '#aaa' }}>
            <div style={{ fontSize: 48, marginBottom: 12 }}>☝️</div>
            <p style={{ fontWeight: 600 }}>Sélectionnez une catégorie</p>
            <p style={{ fontSize: 13 }}>Les meilleurs produits TPT s'afficheront ici, triés par score opportunité</p>
          </div>
        )}

        {selectedSlug && (
          <>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 16 }}>
              <h2 style={{ fontWeight: 700, fontSize: 18, margin: 0 }}>
                {tree.find(c => c.slug === selectedSlug)?.icon ||
                 tree.flatMap(c => c.subcategories || []).find(s => s.slug === selectedSlug)?.icon || '📦'}{' '}
                Top produits — {selectedLabel}
              </h2>
              {!loading && (
                <span style={{
                  background: '#E8F5E9', color: '#1BA94C', borderRadius: 8,
                  padding: '3px 10px', fontSize: 13, fontWeight: 600,
                }}>
                  {products.length} produits
                </span>
              )}
              <span style={{ fontSize: 11, color: '#aaa' }}>trié par score opportunité ↓</span>
            </div>

            {loading && (
              <div style={{ textAlign: 'center', paddingTop: 60 }}>
                <div style={{ fontSize: 36, marginBottom: 8 }}>⏳</div>
                <p style={{ color: '#1BA94C', fontWeight: 600 }}>Chargement des meilleurs produits…</p>
                <p style={{ color: '#aaa', fontSize: 13 }}>Scraping Algolia en temps réel si nécessaire</p>
              </div>
            )}

            {!loading && products.length === 0 && (
              <div style={{
                textAlign: 'center', padding: 48, background: '#FAFAFA',
                borderRadius: 12, border: '1px dashed #DDD',
              }}>
                <div style={{ fontSize: 48, marginBottom: 12 }}>🔍</div>
                <p style={{ color: '#888', fontWeight: 600 }}>Aucun produit trouvé</p>
                <p style={{ color: '#aaa', fontSize: 13 }}>Essayez une autre catégorie ou revenez après le prochain scraping (24h).</p>
              </div>
            )}

            {!loading && products.length > 0 && (
              <ProductTable products={products} showSaveButton />
            )}
          </>
        )}
      </div>
    </div>
  )
}
