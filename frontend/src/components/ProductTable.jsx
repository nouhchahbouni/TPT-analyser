import React, { useState } from 'react'

function ScoreCircle({ value, max = 100 }) {
  const pct = Math.min(value / max, 1)
  const color = pct >= 0.7 ? '#16a34a' : pct >= 0.4 ? '#ea580c' : '#dc2626'
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
      <div style={{
        width: 36, height: 36, borderRadius: '50%',
        border: `3px solid ${color}`, display: 'flex',
        alignItems: 'center', justifyContent: 'center',
        fontSize: 11, fontWeight: 700, color,
      }}>
        {Math.round(value)}
      </div>
    </div>
  )
}

function RevBadge({ value }) {
  const color = value >= 500 ? '#16a34a' : value >= 100 ? '#ea580c' : '#dc2626'
  return <span style={{ color, fontWeight: 700 }}>${value?.toLocaleString() || 0}</span>
}

const COLS = [
  { key: 'thumbnail', label: '', sortable: false, width: 48 },
  { key: 'title', label: 'Produit', sortable: true, width: 220 },
  { key: 'store_badge', label: 'Store', sortable: true, width: 140 },
  { key: 'price', label: 'Prix', sortable: true, width: 60 },
  { key: 'reviews_total', label: 'Reviews ⭐', sortable: true, width: 90 },
  { key: 'favoris', label: 'Favoris ❤️', sortable: true, width: 70 },
  { key: 'monthly_revenue', label: 'Rev/mois', sortable: true, width: 90 },
  { key: 'momentum', label: 'Momentum', sortable: true, width: 100 },
  { key: 'quality_score', label: 'Qualité', sortable: true, width: 70 },
  { key: 'final_opportunity_score', label: 'Opportunité', sortable: true, width: 90 },
]

export default function ProductTable({ products = [], loading = false }) {
  const [sortKey, setSortKey] = useState('final_opportunity_score')
  const [sortDir, setSortDir] = useState(1)  // 1 = desc (best first), -1 = asc

  const handleSort = (key) => {
    if (!COLS.find(c => c.key === key)?.sortable) return
    if (sortKey === key) {
      setSortDir(d => -d)
    } else {
      setSortKey(key)
      setSortDir(-1)
    }
  }

  const sorted = [...products].sort((a, b) => {
    const av = a[sortKey] ?? 0
    const bv = b[sortKey] ?? 0
    if (typeof av === 'string') return sortDir * bv.localeCompare(av)
    // sortDir=1 → desc (high first), sortDir=-1 → asc (low first)
    return sortDir * ((bv || 0) - (av || 0))
  })

  if (loading) return (
    <div style={{ textAlign: 'center', padding: 60, color: '#6b7280' }}>
      Chargement des données...
    </div>
  )

  if (!products.length) return (
    <div style={{ textAlign: 'center', padding: 60, color: '#6b7280' }}>
      Aucun produit trouvé
    </div>
  )

  return (
    <div style={{ overflowX: 'auto', borderRadius: 12, border: '1px solid #e5e7eb' }}>
      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
        <thead>
          <tr style={{ background: '#f9fafb', borderBottom: '1px solid #e5e7eb' }}>
            {COLS.map(col => (
              <th
                key={col.key}
                onClick={() => handleSort(col.key)}
                style={{
                  padding: '10px 12px', textAlign: 'left', fontWeight: 600,
                  color: '#374151', whiteSpace: 'nowrap', width: col.width,
                  cursor: col.sortable ? 'pointer' : 'default',
                  userSelect: 'none',
                }}
              >
                {col.label}
                {col.sortable && sortKey === col.key && (
                  <span style={{ marginLeft: 4 }}>{sortDir === 1 ? '↓' : '↑'}</span>
                )}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sorted.map((p, i) => (
            <tr
              key={p.id || p.url || i}
              style={{
                borderBottom: '1px solid #f3f4f6',
                background: i % 2 === 0 ? '#fff' : '#fafafa',
                transition: 'background 0.1s',
              }}
              onMouseEnter={e => e.currentTarget.style.background = '#f0fdf4'}
              onMouseLeave={e => e.currentTarget.style.background = i % 2 === 0 ? '#fff' : '#fafafa'}
            >
              {/* Thumbnail */}
              <td style={{ padding: '8px 12px' }}>
                {p.thumbnail ? (
                  <img src={p.thumbnail} alt="" style={{ width: 40, height: 40, objectFit: 'cover', borderRadius: 6 }} />
                ) : (
                  <div style={{ width: 40, height: 40, background: '#e5e7eb', borderRadius: 6, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 18 }}>📄</div>
                )}
              </td>

              {/* Title */}
              <td style={{ padding: '8px 12px', maxWidth: 220 }}>
                <a
                  href={p.url || p.product_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  style={{ color: '#1d4ed8', fontWeight: 600, textDecoration: 'none', display: 'block', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
                  title={p.title}
                >
                  {p.title}
                </a>
                {p.has_bestseller && (
                  <span style={{ fontSize: 10, background: '#fef3c7', color: '#92400e', padding: '1px 6px', borderRadius: 10, fontWeight: 700 }}>
                    BEST SELLER
                  </span>
                )}
              </td>

              {/* Store + badge */}
              <td style={{ padding: '8px 12px' }}>
                <div style={{ fontWeight: 500, color: '#374151', fontSize: 12, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: 130 }}>
                  {p.shop_name || p.store?.name || '—'}
                </div>
                <div style={{ fontSize: 11, marginTop: 2 }}>{p.store_badge || p.store?.badge || ''}</div>
              </td>

              {/* Prix */}
              <td style={{ padding: '8px 12px' }}>
                {p.original_price && p.original_price > p.price ? (
                  <div>
                    <span style={{ fontWeight: 700, color: '#dc2626' }}>${p.price?.toFixed(2)}</span>
                    <span style={{ marginLeft: 4, fontSize: 11, color: '#9ca3af', textDecoration: 'line-through' }}>${p.original_price?.toFixed(2)}</span>
                  </div>
                ) : (
                  <span style={{ fontWeight: 600 }}>${p.price?.toFixed(2) || '0.00'}</span>
                )}
              </td>

              {/* Reviews */}
              <td style={{ padding: '8px 12px' }}>
                <div style={{ fontWeight: 600 }}>{p.reviews_total?.toLocaleString() || 0}</div>
                <div style={{ fontSize: 11, color: '#f59e0b' }}>{'⭐'.repeat(Math.round(p.rating || 0))}</div>
              </td>

              {/* Favoris */}
              <td style={{ padding: '8px 12px', color: '#ec4899', fontWeight: 600 }}>
                ❤️ {p.favoris?.toLocaleString() || 0}
              </td>

              {/* Revenue mensuel */}
              <td style={{ padding: '8px 12px' }}>
                <RevBadge value={p.monthly_revenue} />
              </td>

              {/* Momentum */}
              <td style={{ padding: '8px 12px' }}>
                <span style={{ fontSize: 16 }}>{p.momentum_label || '📉'}</span>
                <span style={{ fontSize: 11, color: '#6b7280', marginLeft: 4 }}>
                  {p.momentum ? `${(p.momentum * 100).toFixed(2)}%` : '—'}
                </span>
              </td>

              {/* Qualité */}
              <td style={{ padding: '8px 12px' }}>
                <ScoreCircle value={p.quality_score || 0} />
              </td>

              {/* Score opportunité final */}
              <td style={{ padding: '8px 12px' }}>
                <ScoreCircle value={p.final_opportunity_score || p.opportunity_score || 0} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
