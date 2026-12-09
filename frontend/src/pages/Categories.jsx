import React, { useEffect, useState } from 'react'
import axios from 'axios'
import ProductTable from '../components/ProductTable.jsx'

const MOMENTUM_COLOR = { '🔥': '#E8463A', '📈': '#1BA94C', '➡️': '#999', '📉': '#ff9800' }

function CategoryCard({ cat, selected, onClick }) {
  const isSelected = selected === cat.slug
  return (
    <div
      onClick={() => onClick(cat)}
      style={{
        background: isSelected ? '#F0FDF4' : '#fff',
        border: isSelected ? '2px solid #1BA94C' : '1px solid #E8E8E8',
        borderRadius: 12, padding: '16px 14px', cursor: 'pointer',
        transition: 'all .15s', textAlign: 'center',
        boxShadow: isSelected ? '0 2px 10px #1BA94C33' : '0 1px 3px #0001',
      }}
    >
      <div style={{ fontSize: 28, marginBottom: 6 }}>{cat.icon}</div>
      <div style={{ fontWeight: 700, fontSize: 12, color: '#2D2D2D', marginBottom: 4, lineHeight: 1.3 }}>
        {cat.label}
      </div>
      {cat.product_count > 0 && (
        <div style={{ fontSize: 11, color: '#1BA94C', fontWeight: 600 }}>
          {cat.product_count.toLocaleString()} produits
        </div>
      )}
    </div>
  )
}

export default function Categories() {
  const [tree, setTree] = useState([])
  const [selectedMain, setSelectedMain] = useState(null)
  const [selectedSub, setSelectedSub] = useState(null)
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(false)
  const [search, setSearch] = useState('')

  useEffect(() => {
    axios.get('/api/categories').then(r => setTree(r.data)).catch(() => {})
  }, [])

  const loadProducts = async (slug, label) => {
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

  const selectMain = (cat) => {
    setSelectedMain(cat.slug)
    setSelectedSub(null)
    loadProducts(cat.slug, cat.label)
  }

  const selectSub = (sub) => {
    setSelectedSub(sub.slug)
    loadProducts(sub.slug, sub.label)
  }

  const filteredTree = search
    ? tree.filter(cat =>
        cat.label.toLowerCase().includes(search.toLowerCase()) ||
        cat.subcategories?.some(s => s.label.toLowerCase().includes(search.toLowerCase()))
      )
    : tree

  const activeMain = tree.find(c => c.slug === selectedMain)
  const activeSub = activeMain?.subcategories?.find(s => s.slug === selectedSub)
  const activeLabel = activeSub ? activeSub.label : activeMain?.label

  return (
    <div>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 24, flexWrap: 'wrap' }}>
        <h2 style={{ fontWeight: 700, fontSize: 22, margin: 0 }}>📚 Catégories TPT</h2>
        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Rechercher..."
          style={{
            padding: '8px 14px', borderRadius: 8, border: '1px solid #E0E0E0',
            fontSize: 14, outline: 'none', minWidth: 200,
          }}
        />
      </div>

      {/* Main categories grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(130px, 1fr))',
        gap: 10, marginBottom: 20,
      }}>
        {filteredTree.map(cat => (
          <CategoryCard key={cat.slug} cat={cat} selected={selectedMain} onClick={selectMain} />
        ))}
      </div>

      {/* Subcategories strip */}
      {activeMain && activeMain.subcategories?.length > 0 && (
        <div style={{
          background: '#F8FFF9', border: '1px solid #C8E6C9', borderRadius: 10,
          padding: '14px 16px', marginBottom: 24,
        }}>
          <div style={{ fontSize: 12, color: '#666', fontWeight: 600, marginBottom: 10, textTransform: 'uppercase', letterSpacing: 1 }}>
            Sous-catégories — {activeMain.label}
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {/* "All" button */}
            <button
              onClick={() => { setSelectedSub(null); loadProducts(activeMain.slug, activeMain.label) }}
              style={{
                padding: '6px 14px', borderRadius: 20, border: 'none', cursor: 'pointer',
                fontSize: 13, fontWeight: 600,
                background: !selectedSub ? '#1BA94C' : '#E8F5E9',
                color: !selectedSub ? '#fff' : '#1BA94C',
                transition: 'all .15s',
              }}
            >
              Tous
            </button>
            {activeMain.subcategories.map(sub => (
              <button
                key={sub.slug}
                onClick={() => selectSub(sub)}
                style={{
                  padding: '6px 14px', borderRadius: 20, border: 'none', cursor: 'pointer',
                  fontSize: 13, fontWeight: 600,
                  background: selectedSub === sub.slug ? '#1BA94C' : '#E8F5E9',
                  color: selectedSub === sub.slug ? '#fff' : '#1BA94C',
                  transition: 'all .15s',
                  display: 'flex', alignItems: 'center', gap: 5,
                }}
              >
                <span>{sub.icon}</span>
                <span>{sub.label}</span>
                {sub.product_count > 0 && (
                  <span style={{
                    background: selectedSub === sub.slug ? '#ffffff44' : '#1BA94C22',
                    borderRadius: 10, padding: '0 6px', fontSize: 11,
                  }}>{sub.product_count}</span>
                )}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Loading */}
      {loading && (
        <div style={{ textAlign: 'center', padding: 48 }}>
          <div style={{ fontSize: 36, marginBottom: 8 }}>⏳</div>
          <p style={{ color: '#1BA94C', fontWeight: 600 }}>Chargement des meilleurs produits...</p>
          <p style={{ color: '#aaa', fontSize: 13 }}>Scraping Algolia en temps réel si nécessaire</p>
        </div>
      )}

      {/* Products */}
      {!loading && selectedMain && (
        <>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 16 }}>
            <h3 style={{ fontWeight: 700, fontSize: 18, margin: 0 }}>
              {activeSub ? activeSub.icon : activeMain?.icon} Top produits — {activeLabel}
            </h3>
            <span style={{
              background: '#E8F5E9', color: '#1BA94C', borderRadius: 8,
              padding: '3px 10px', fontSize: 13, fontWeight: 600,
            }}>{products.length} produits</span>
            <span style={{ fontSize: 12, color: '#aaa' }}>trié par score opportunité ↓</span>
          </div>

          {products.length === 0 ? (
            <div style={{
              textAlign: 'center', padding: 48, background: '#FAFAFA',
              borderRadius: 12, border: '1px dashed #DDD',
            }}>
              <div style={{ fontSize: 48, marginBottom: 12 }}>🔍</div>
              <p style={{ color: '#888', fontWeight: 600 }}>Aucun produit trouvé pour cette catégorie.</p>
              <p style={{ color: '#aaa', fontSize: 13 }}>
                Essayez une sous-catégorie, ou revenez après le prochain scraping (toutes les 24h).
              </p>
            </div>
          ) : (
            <ProductTable products={products} showSaveButton />
          )}
        </>
      )}

      {!selectedMain && !loading && (
        <div style={{ textAlign: 'center', padding: 40, color: '#aaa' }}>
          <div style={{ fontSize: 48, marginBottom: 8 }}>☝️</div>
          <p>Cliquez sur une catégorie pour voir les meilleurs produits TPT</p>
        </div>
      )}
    </div>
  )
}
