import { useState } from 'react'
import { useAuth } from '../AuthContext'
import { useNavigate, useSearchParams } from 'react-router-dom'

const API = import.meta.env.VITE_API_URL || ''
const STRIPE_PUBLIC_KEY = 'pk_live_51UkXGSPO1ccyvfXrQAtiqmRPbTnFdDrcnXT5mT8R7YusFUvYKnkUS64UWlwEihVXKCn4F70uP9sPhxtSbuC01fSp00tUj0XMss' // live key

const PLANS = [
  {
    id: 'free',
    name: 'Free',
    price: '$0',
    period: '/mois',
    desc: 'Pour découvrir TPT Analyser',
    features: [
      '10 recherches / mois',
      'Top 50 produits',
      'Scores de base',
      'Export limité',
    ],
    cta: 'Plan actuel',
    disabled: true,
    color: '#6b7280',
  },
  {
    id: 'pro',
    name: 'Pro',
    price: '$19',
    period: '/mois',
    desc: 'Pour les créateurs sérieux',
    features: [
      'Recherches illimitées',
      'Top 50 en temps réel',
      'Scores avancés + momentum',
      'Export CSV illimité',
      'Alertes email',
      'Analyse de stores',
    ],
    cta: 'Essayer 15 jours gratuits',
    popular: true,
    color: '#1BA94C',
  },
  {
    id: 'agency',
    name: 'Agency',
    price: '$49',
    period: '/mois',
    desc: 'Pour les agences & équipes',
    features: [
      'Tout ce qui est dans Pro',
      '5 comptes utilisateurs',
      'API access',
      'Support prioritaire',
      'Rapports personnalisés',
      'Onboarding dédié',
    ],
    cta: 'Essayer 15 jours gratuits',
    color: '#7c3aed',
  },
]

export default function Pricing() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const [loading, setLoading] = useState(null)
  const paymentStatus = searchParams.get('payment')

  async function handleSubscribe(plan) {
    if (!user) {
      navigate('/login')
      return
    }
    setLoading(plan)
    try {
      const res = await fetch(`${API}/api/stripe/create-checkout-session`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          plan,
          email: user.email,
          success_url: window.location.origin + '/dashboard',
          cancel_url: window.location.origin + '/pricing',
        }),
      })
      const data = await res.json()
      if (data.url) {
        window.location.href = data.url
      } else {
        alert('Erreur: ' + (data.detail || 'Impossible de créer la session'))
      }
    } catch (e) {
      alert('Erreur réseau: ' + e.message)
    } finally {
      setLoading(null)
    }
  }

  return (
    <div style={{ padding: '32px 24px', maxWidth: 960, margin: '0 auto' }}>
      {paymentStatus === 'success' && (
        <div style={{
          background: '#d1fae5', border: '1px solid #6ee7b7', borderRadius: 8,
          padding: '12px 20px', marginBottom: 24, color: '#065f46', fontWeight: 600,
        }}>
          Paiement réussi ! Votre abonnement est maintenant actif.
        </div>
      )}
      {paymentStatus === 'cancelled' && (
        <div style={{
          background: '#fef3c7', border: '1px solid #fcd34d', borderRadius: 8,
          padding: '12px 20px', marginBottom: 24, color: '#92400e',
        }}>
          Paiement annulé. Vous pouvez réessayer à tout moment.
        </div>
      )}

      <div style={{ textAlign: 'center', marginBottom: 40 }}>
        <h1 style={{ fontSize: 32, fontWeight: 700, margin: '0 0 8px' }}>
          Choisissez votre plan
        </h1>
        <p style={{ color: '#6b7280', fontSize: 16 }}>
          Commencez gratuitement, upgradez quand vous êtes prêt
        </p>
      </div>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
        gap: 24,
      }}>
        {PLANS.map(plan => (
          <div key={plan.id} style={{
            background: '#fff',
            border: plan.popular ? `2px solid ${plan.color}` : '1px solid #e5e7eb',
            borderRadius: 16,
            padding: '28px 24px',
            position: 'relative',
            boxShadow: plan.popular ? '0 4px 24px rgba(27,169,76,0.15)' : '0 1px 4px rgba(0,0,0,0.06)',
          }}>
            {plan.popular && (
              <div style={{
                position: 'absolute', top: -12, left: '50%', transform: 'translateX(-50%)',
                background: plan.color, color: '#fff', fontSize: 12, fontWeight: 700,
                padding: '4px 14px', borderRadius: 20,
              }}>
                LE PLUS POPULAIRE
              </div>
            )}
            <div style={{ color: plan.color, fontWeight: 700, fontSize: 14, marginBottom: 4 }}>
              {plan.name}
            </div>
            <div style={{ fontSize: 36, fontWeight: 800, margin: '4px 0' }}>
              {plan.price}<span style={{ fontSize: 16, fontWeight: 400, color: '#6b7280' }}>{plan.period}</span>
            </div>
            <div style={{ color: '#6b7280', fontSize: 14, marginBottom: 24 }}>{plan.desc}</div>

            <ul style={{ listStyle: 'none', padding: 0, margin: '0 0 28px', display: 'flex', flexDirection: 'column', gap: 10 }}>
              {plan.features.map((f, i) => (
                <li key={i} style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 14, color: '#374151' }}>
                  <span style={{ color: plan.color, fontWeight: 700 }}>✓</span> {f}
                </li>
              ))}
            </ul>

            <button
              onClick={() => !plan.disabled && handleSubscribe(plan.id)}
              disabled={plan.disabled || loading === plan.id}
              style={{
                width: '100%',
                padding: '12px 0',
                borderRadius: 8,
                border: 'none',
                background: plan.disabled ? '#f3f4f6' : plan.color,
                color: plan.disabled ? '#9ca3af' : '#fff',
                fontWeight: 700,
                fontSize: 15,
                cursor: plan.disabled ? 'default' : 'pointer',
                transition: 'opacity 0.2s',
                opacity: loading === plan.id ? 0.7 : 1,
              }}
            >
              {loading === plan.id ? 'Redirection...' : plan.cta}
            </button>
          </div>
        ))}
      </div>

      <div style={{ textAlign: 'center', marginTop: 32 }}>
        <div style={{
          display: 'inline-block', background: '#f0fdf4', border: '1px solid #bbf7d0',
          borderRadius: 8, padding: '10px 24px', marginBottom: 12,
          color: '#15803d', fontWeight: 600, fontSize: 14,
        }}>
          🎁 15 jours d'essai gratuit — aucune carte requise
        </div>
        <p style={{ color: '#9ca3af', fontSize: 13, margin: 0 }}>
          Paiement sécurisé par Stripe · Annulez à tout moment · Aucun engagement
        </p>
      </div>
    </div>
  )
}
