import React, { useEffect, useState } from 'react'
import axios from 'axios'
import ProductTable from '../components/ProductTable.jsx'

const CATEGORY_ICONS = {
  math: '📐', reading: '📖', writing: '✏️', science: '🔬',
  'social-studies': '🌍', 'social-emotional-learning': '💚',
  'back-to-school': '🎒', 'teacher-tools': '🛠️', 'classroom-decor': '🎨',
  'special-education': '⭐', 'foreign-language': '🌐', ela: '📚',
  phonics: '🔤', 'sight-words': '👁️', multiplication: '✖️',
  fractions: '½', geometry: '📏', algebra: '🔢',
  biology: '🧬', history: '🏛️', geography: '🗺️',
  kindergarten: '🌟', 'first-grade': '1️⃣', 'second-grade': '2️⃣',
  'third-grade': '3️⃣', 'fourth-grade': '4️⃣', 'fifth-grade': '5️⃣',
  'middle-school': '🏫', 'high-school': '🎓',
  worksheets: '📋', 'task-cards': '🃏', 'google-slides': '💻',
  'digital-activities': '📱',
}

const MOMENTUM_COLOR = { '🔥': '#E8463A', '📈': '#1BA94C', '➡️': '#999', '📉': '#ff9800' }

export default function Categories() {
  const [categories, setCategories] = useState([])
  const [selected, setSelected] = useState(null)
  const [selectedName, setSelectedName] = useState('')
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(false)
  const [search, setSearch] = useState('')

  useEffect(() => {
    axios.get('/api/categories').then(r => setCategories(r.data)).catch(() => {})
  }, [])

  const selectCategory = async (slug, name) => {
    setSelected(slug)
    setSelectedName(name)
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

  const filtered = categories.filter(cat => {
    if (!search) return true
    const name = (cat.name || cat.category || cat.slug || '').toLowerCase()
    return name.includes(search.toLowerCase())
  })

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 24, flexWrap: 'wrap' }}>
        <h2 style={{ fontWeight: 700, fontSize: 22, margin: 0 }}>📚 Catégories TPT</h2>
        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Rechercher une catégorie..."
          style={{
            padding: '8px 14px', borderRadius: 8, border: '1px solid #E0E0E0',
            fontSize: 14, outline: 'none', minWidth: 220,
          }}
        />
        <span style={{ color: '#888', fontSize: 13 }}>{filtered.length} catégories</span>
      </div>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))',
        gap: 12, marginBottom: 36,
      }}>
        {filtered.map(cat => {
          const slug = cat.slug || cat.category?.toLowerCase().replace(/ /g, '-') || ''
          const name = cat.name || cat.category || slug.replace(/-/g, ' ')
          const icon = cat.icon || CATEGORY_ICONS[slug] || '📦'
          const momentum = cat.avg_momentum || '➡️'
          const isSelected = selected === slug

          return (
            <div
              key={slug}
              onClick={() => selectCategory(slug, name)}
              style={{
                background: isSelected ? '#F0FDF4' : '#fff',
                border: isSelected ? '2px solid #1BA94C' : '1px solid #E8E8E8',
                borderRadius: 12, padding: '16px 12px', cursor: 'pointer',
                transition: 'all .15s', textAlign: 'center',
                boxShadow: isSelected ? '0 2px 8px #1BA94C33' : '0 1px 3px #0001',
              }}
            >
              <div style={{ fontSize: 28, marginBottom: 6 }}>{icon}</div>
              <div style={{ fontWeight: 700, fontSize: 12, color: '#2D2D2D', marginBottom: 4, lineHeight: 1.3 }}>
                {name.replace(/-/g, ' ')}
              </div>
              <div style={{ fontSize: 11, color: '#888', marginBottom: 6 }}>
                {(cat.product_count || 0).toLocaleString()} produits
              </div>
              <span style={{
                display: 'inline-block', padding: '1px 8px', borderRadius: 10,
                background: (MOMENTUM_COLOR[momentum] || '#999') + '22',
                color: MOMENTUM_COLOR[momentum] || '#999', fontSize: 15,
              }}>{momentum}</span>
            </div>
          )
        })}
      </div>

      {loading && (
        <div style={{ textAlign: 'center', padding: 40 }}>
          <div style={{ fontSize: 32, marginBottom: 8 }}>⏳</div>
          <p style={{ color: '#1BA94C', fontWeight: 600 }}>Chargement des produits...</p>
        </div>
      )}

      {selected && !loading && (
        <>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 16 }}>
            <h3 style={{ fontWeight: 700, fontSize: 18, margin: 0 }}>
              {CATEGORY_ICONS[selected] || '📦'} Top produits — {selectedName}
            </h3>
            <span style={{
              background: '#E8F5E9', color: '#1BA94C', borderRadius: 8,
              padding: '3px 10px', fontSize: 13, fontWeight: 600,
            }}>{products.length} produits</span>
          </div>

          {products.length === 0 ? (
            <div style={{
              textAlign: 'center', padding: 48, background: '#FAFAFA',
              borderRadius: 12, border: '1px dashed #DDD',
            }}>
              <div style={{ fontSize: 48, marginBottom: 12 }}>🔍</div>
              <p style={{ color: '#888', fontWeight: 600 }}>Aucun produit trouvé pour cette catégorie.</p>
              <p style={{ color: '#aaa', fontSize: 13 }}>
                Les produits seront disponibles après le prochain scraping automatique.
              </p>
            </div>
          ) : (
            <ProductTable products={products} showSaveButton />
          )}
        </>
      )}
    </div>
  )
}
