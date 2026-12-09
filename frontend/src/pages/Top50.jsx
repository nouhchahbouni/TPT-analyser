import React, { useEffect, useState } from 'react'
import axios from 'axios'
import ProductTable from '../components/ProductTable.jsx'

const SORT_OPTIONS = [
  { value: 'final_opportunity_score', label: '🚀 Score final' },
  { value: 'opportunity_score', label: '💡 Opportunité' },
  { value: 'quality_score', label: '⭐ Qualité' },
  { value: 'monthly_revenue', label: '💰 Rev/mois' },
  { value: 'total_revenue', label: '💵 Rev total' },
  { value: 'momentum', label: '🔥 Momentum' },
  { value: 'market_proof', label: '📊 Preuve marché' },
  { value: 'optim_score', label: '🎯 Optim SEO' },
]

export default function Top50() {
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [sortBy, setSortBy] = useState('final_opportunity_score')

  const fetchTop50 = async (sort) => {
    setLoading(true)
    try {
      const res = await axios.get(`/api/top50?sort_by=${sort}&limit=50`)
      setProducts(res.data)
    } catch {
      setProducts([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchTop50(sortBy)
  }, [sortBy])

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 20 }}>
        <h2 style={{ fontWeight: 700, fontSize: 22 }}>🏆 Top 50 Produits</h2>
        <div style={{ display: 'flex', gap: 8 }}>
          {SORT_OPTIONS.map(opt => (
            <button
              key={opt.value}
              onClick={() => setSortBy(opt.value)}
              style={{
                padding: '6px 14px',
                borderRadius: 20,
                border: sortBy === opt.value ? '2px solid #1BA94C' : '1px solid #E0E0E0',
                background: sortBy === opt.value ? '#E8F5E9' : '#fff',
                color: sortBy === opt.value ? '#1BA94C' : '#666',
                fontWeight: sortBy === opt.value ? 700 : 400,
                fontSize: 12,
                cursor: 'pointer',
              }}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      <ProductTable products={products} loading={loading} />
    </div>
  )
}
