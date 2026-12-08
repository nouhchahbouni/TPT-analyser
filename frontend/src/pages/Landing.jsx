import React from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../AuthContext'

export default function Landing() {
  const navigate = useNavigate()
  const { user } = useAuth()

  const handleCTA = () => {
    if (user) navigate('/dashboard')
    else navigate('/login')
  }

  return (
    <div style={{ fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif', background: '#fff', color: '#1a1a1a' }}>

      {/* NAV */}
      <nav style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '18px 60px', borderBottom: '1px solid #f0f0f0', position: 'sticky', top: 0, background: '#fff', zIndex: 100 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{ background: '#1BA94C', borderRadius: 8, width: 36, height: 36, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <span style={{ color: '#fff', fontWeight: 800, fontSize: 14 }}>TPT</span>
          </div>
          <span style={{ fontWeight: 700, fontSize: 18, color: '#1a1a1a' }}>TPT Analyser</span>
        </div>
        <div style={{ display: 'flex', gap: 32, alignItems: 'center' }}>
          <a href="#features" style={styles.navLink}>Features</a>
          <a href="#pricing" style={styles.navLink}>Pricing</a>
          <a href="#faq" style={styles.navLink}>FAQ</a>
          <button onClick={handleCTA} style={styles.navCTA}>
            {user ? 'Go to Dashboard →' : 'Start Free →'}
          </button>
        </div>
      </nav>

      {/* HERO */}
      <section style={{ textAlign: 'center', padding: '100px 20px 80px', background: 'linear-gradient(180deg, #f0faf3 0%, #fff 100%)' }}>
        <div style={{ display: 'inline-block', background: '#E8F5E9', color: '#1BA94C', borderRadius: 20, padding: '6px 16px', fontSize: 13, fontWeight: 600, marginBottom: 24 }}>
          🔥 Used by 500+ TPT sellers
        </div>
        <h1 style={{ fontSize: 56, fontWeight: 800, lineHeight: 1.1, maxWidth: 760, margin: '0 auto 24px', color: '#1a1a1a' }}>
          Find What Sells on TPT.<br />
          <span style={{ color: '#1BA94C' }}>Before Your Competitors Do.</span>
        </h1>
        <p style={{ fontSize: 20, color: '#555', maxWidth: 580, margin: '0 auto 40px', lineHeight: 1.6 }}>
          Real-time market intelligence for TeachersPayTeachers sellers. Discover trending products, analyze top stores, and spot opportunities before they explode.
        </p>
        <div style={{ display: 'flex', gap: 16, justifyContent: 'center', flexWrap: 'wrap' }}>
          <button onClick={handleCTA} style={styles.heroCTA}>
            Start for Free — No credit card needed
          </button>
          <button onClick={() => document.getElementById('features').scrollIntoView({ behavior: 'smooth' })} style={styles.heroSecondary}>
            See how it works ↓
          </button>
        </div>
        <p style={{ marginTop: 20, fontSize: 13, color: '#999' }}>✓ Free plan available &nbsp;·&nbsp; ✓ Setup in 2 minutes &nbsp;·&nbsp; ✓ Cancel anytime</p>

        {/* Dashboard preview */}
        <div style={{ marginTop: 60, background: '#1a1a1a', borderRadius: 16, padding: 3, maxWidth: 900, margin: '60px auto 0', boxShadow: '0 40px 80px rgba(0,0,0,0.15)' }}>
          <div style={{ background: '#2d2d2d', borderRadius: '14px 14px 0 0', padding: '10px 16px', display: 'flex', gap: 6 }}>
            <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#FF5F57' }} />
            <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#FFBD2E' }} />
            <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#28C840' }} />
          </div>
          <div style={{ background: '#fff', borderRadius: '0 0 12px 12px', padding: 24 }}>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 24 }}>
              {[
                { label: 'Products Tracked', value: '45,000+', icon: '📊', color: '#E8F5E9' },
                { label: 'Trending Today', value: '127', icon: '🔥', color: '#FFF3E0' },
                { label: 'Top Rev / Month', value: '$52,400', icon: '💰', color: '#E3F2FD' },
                { label: 'Best Category', value: 'Math', icon: '📐', color: '#F3E5F5' },
              ].map(stat => (
                <div key={stat.label} style={{ background: stat.color, borderRadius: 10, padding: 16 }}>
                  <div style={{ fontSize: 24, marginBottom: 4 }}>{stat.icon}</div>
                  <div style={{ fontWeight: 800, fontSize: 20, color: '#1a1a1a' }}>{stat.value}</div>
                  <div style={{ fontSize: 11, color: '#666' }}>{stat.label}</div>
                </div>
              ))}
            </div>
            <div style={{ background: '#f9f9f9', borderRadius: 10, overflow: 'hidden' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr 1fr 1fr 1fr', padding: '10px 16px', background: '#f0f0f0', fontSize: 11, fontWeight: 700, color: '#666' }}>
                <span>PRODUCT</span><span>STORE</span><span>PRICE</span><span>REV/MONTH</span><span>TREND</span>
              </div>
              {[
                { title: 'Editable Teacher Planner 2026-2027', store: 'One Stop Teacher Shop', price: '$18', rev: '$13,584', trend: '🔥' },
                { title: 'STEM Bins® STEAM Bins®', store: 'Brooke Brown', price: '$7.50', rev: '$3,848', trend: '📈' },
                { title: 'Reading Interactive Notebook', store: 'Lovin Lit', price: '$14.95', rev: '$2,595', trend: '📈' },
                { title: 'End of Year Awards Editable', store: 'Teaching With A Mountain View', price: '$8.99', rev: '$1,479', trend: '➡️' },
              ].map((p, i) => (
                <div key={i} style={{ display: 'grid', gridTemplateColumns: '2fr 1fr 1fr 1fr 1fr', padding: '12px 16px', borderBottom: '1px solid #f0f0f0', fontSize: 12, alignItems: 'center', background: i % 2 === 0 ? '#fff' : '#fafafa' }}>
                  <span style={{ fontWeight: 600, color: '#1a1a1a' }}>{p.title}</span>
                  <span style={{ color: '#1BA94C', fontWeight: 600 }}>{p.store}</span>
                  <span>{p.price}</span>
                  <span style={{ color: '#1BA94C', fontWeight: 700 }}>{p.rev}</span>
                  <span style={{ fontSize: 18 }}>{p.trend}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* LOGOS / SOCIAL PROOF */}
      <section style={{ padding: '40px 60px', borderTop: '1px solid #f0f0f0', borderBottom: '1px solid #f0f0f0', textAlign: 'center' }}>
        <p style={{ color: '#999', fontSize: 13, marginBottom: 24, fontWeight: 600, letterSpacing: 1 }}>TRUSTED BY SELLERS FROM</p>
        <div style={{ display: 'flex', justifyContent: 'center', gap: 48, alignItems: 'center', flexWrap: 'wrap' }}>
          {['Math', 'ELA', 'Science', 'Social Studies', 'SEL', 'Special Ed'].map(cat => (
            <span key={cat} style={{ fontSize: 15, fontWeight: 700, color: '#bbb' }}>{cat}</span>
          ))}
        </div>
      </section>

      {/* FEATURES */}
      <section id="features" style={{ padding: '100px 60px', maxWidth: 1100, margin: '0 auto' }}>
        <div style={{ textAlign: 'center', marginBottom: 64 }}>
          <h2 style={{ fontSize: 40, fontWeight: 800, marginBottom: 16 }}>Everything you need to win on TPT</h2>
          <p style={{ fontSize: 18, color: '#666', maxWidth: 500, margin: '0 auto' }}>Stop guessing. Start selling with data-driven insights.</p>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 32 }}>
          {[
            { icon: '🔥', title: 'Trending Products', desc: 'See which products are gaining momentum right now. Spot trends before they peak and create resources buyers actually want.' },
            { icon: '💰', title: 'Revenue Estimates', desc: 'Get monthly and total revenue estimates for any product. Know exactly how much top sellers are making in your niche.' },
            { icon: '🏆', title: 'Top 50 Rankings', desc: 'Sortable rankings by revenue, sales, momentum and optimization score. Find the best opportunities in seconds.' },
            { icon: '🏪', title: 'Store Analysis', desc: 'Analyze any TPT store — followers, product count, top sellers. Learn from the best in your category.' },
            { icon: '📊', title: 'Category Intelligence', desc: 'Deep dive into any category. See market size, competition level, and the highest-performing products.' },
            { icon: '🎯', title: 'Optimization Score', desc: 'Know exactly how well optimized a listing is — title keywords, pricing, images, description, bestseller badge.' },
          ].map(f => (
            <div key={f.title} style={{ padding: 32, borderRadius: 16, border: '1px solid #f0f0f0', transition: 'all .2s' }}
              onMouseEnter={e => e.currentTarget.style.boxShadow = '0 8px 32px rgba(27,169,76,0.1)'}
              onMouseLeave={e => e.currentTarget.style.boxShadow = 'none'}
            >
              <div style={{ fontSize: 36, marginBottom: 16 }}>{f.icon}</div>
              <h3 style={{ fontWeight: 700, fontSize: 18, marginBottom: 10 }}>{f.title}</h3>
              <p style={{ color: '#666', fontSize: 14, lineHeight: 1.7 }}>{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* TESTIMONIALS */}
      <section style={{ background: '#f9fafb', padding: '80px 60px' }}>
        <div style={{ maxWidth: 900, margin: '0 auto', textAlign: 'center' }}>
          <h2 style={{ fontSize: 36, fontWeight: 800, marginBottom: 48 }}>Sellers love TPT Analyser</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 24 }}>
            {[
              { quote: "I found a gap in the 3rd grade math market and launched a product that made $2,400 in its first month. TPT Analyser showed me exactly what was missing.", name: 'Sarah M.', role: 'Math Teacher Seller', stars: 5 },
              { quote: "Before this tool I was creating products based on gut feeling. Now I look at the data first. My revenue doubled in 3 months.", name: 'Jennifer K.', role: 'ELA Seller', stars: 5 },
              { quote: "The store analysis feature alone is worth it. I study what top sellers do and model my listings after theirs. Game changer.", name: 'Michael R.', role: 'Science Resources Creator', stars: 5 },
            ].map(t => (
              <div key={t.name} style={{ background: '#fff', borderRadius: 16, padding: 28, textAlign: 'left', border: '1px solid #f0f0f0' }}>
                <div style={{ color: '#FFB800', fontSize: 16, marginBottom: 12 }}>{'★'.repeat(t.stars)}</div>
                <p style={{ fontSize: 14, color: '#444', lineHeight: 1.7, marginBottom: 20, fontStyle: 'italic' }}>"{t.quote}"</p>
                <div>
                  <div style={{ fontWeight: 700, fontSize: 14 }}>{t.name}</div>
                  <div style={{ fontSize: 12, color: '#999' }}>{t.role}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* PRICING */}
      <section id="pricing" style={{ padding: '100px 60px', maxWidth: 1000, margin: '0 auto' }}>
        <div style={{ textAlign: 'center', marginBottom: 60 }}>
          <h2 style={{ fontSize: 40, fontWeight: 800, marginBottom: 16 }}>Simple, transparent pricing</h2>
          <p style={{ fontSize: 18, color: '#666' }}>Start free. Upgrade when you're ready.</p>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 24, alignItems: 'start' }}>
          {[
            {
              name: 'Free', price: '$0', period: 'forever',
              features: ['10 product searches/month', 'Top 50 rankings', 'Basic category view', 'Email support'],
              cta: 'Get Started Free', highlight: false,
            },
            {
              name: 'Pro', price: '$19', period: '/month',
              features: ['Unlimited searches', 'Full Top 50 + sorting', 'Store analysis', 'Revenue estimates', 'Momentum tracking', 'CSV export', 'Priority support'],
              cta: 'Start Pro — $19/mo', highlight: true,
              badge: '🔥 Most Popular',
            },
            {
              name: 'Agency', price: '$49', period: '/month',
              features: ['Everything in Pro', 'Multi-niche tracking', 'API access', 'Team members (3)', 'Custom alerts', 'Dedicated support'],
              cta: 'Start Agency', highlight: false,
            },
          ].map(plan => (
            <div key={plan.name} style={{
              borderRadius: 20, padding: 36,
              border: plan.highlight ? '2px solid #1BA94C' : '1px solid #e0e0e0',
              background: plan.highlight ? 'linear-gradient(135deg, #f0faf3, #fff)' : '#fff',
              position: 'relative',
            }}>
              {plan.badge && (
                <div style={{ position: 'absolute', top: -14, left: '50%', transform: 'translateX(-50%)', background: '#1BA94C', color: '#fff', padding: '4px 16px', borderRadius: 20, fontSize: 12, fontWeight: 700, whiteSpace: 'nowrap' }}>
                  {plan.badge}
                </div>
              )}
              <div style={{ fontWeight: 700, fontSize: 16, color: '#666', marginBottom: 8 }}>{plan.name}</div>
              <div style={{ display: 'flex', alignItems: 'baseline', gap: 4, marginBottom: 24 }}>
                <span style={{ fontSize: 48, fontWeight: 800, color: '#1a1a1a' }}>{plan.price}</span>
                <span style={{ color: '#999', fontSize: 14 }}>{plan.period}</span>
              </div>
              <ul style={{ listStyle: 'none', padding: 0, marginBottom: 32 }}>
                {plan.features.map(f => (
                  <li key={f} style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12, fontSize: 14, color: '#444' }}>
                    <span style={{ color: '#1BA94C', fontWeight: 700 }}>✓</span> {f}
                  </li>
                ))}
              </ul>
              <button onClick={handleCTA} style={{
                width: '100%', padding: '14px', borderRadius: 10, border: 'none', cursor: 'pointer', fontWeight: 700, fontSize: 15,
                background: plan.highlight ? '#1BA94C' : '#f5f5f5',
                color: plan.highlight ? '#fff' : '#1a1a1a',
              }}>
                {plan.cta}
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* FAQ */}
      <section id="faq" style={{ background: '#f9fafb', padding: '80px 60px' }}>
        <div style={{ maxWidth: 700, margin: '0 auto' }}>
          <h2 style={{ fontSize: 36, fontWeight: 800, marginBottom: 48, textAlign: 'center' }}>Frequently Asked Questions</h2>
          {[
            { q: 'Is the data real-time?', a: 'Yes. Our scraper pulls fresh data from TPT every 24 hours, so you always see the latest trends and rankings.' },
            { q: 'How accurate are the revenue estimates?', a: 'Our estimates are based on review counts, favorites, and downloads, combined with pricing. They are estimates, not exact figures, but accurate enough to identify winning products.' },
            { q: 'Can I cancel anytime?', a: 'Absolutely. No contracts, no commitments. Cancel your subscription anytime from your account settings.' },
            { q: 'Do I need a TPT account to use this?', a: 'No. TPT Analyser works independently. You just need an account on our platform.' },
            { q: 'What categories are covered?', a: 'All major TPT categories: Math, ELA, Science, Social Studies, SEL, Special Education, Foreign Language, Teacher Tools, and more.' },
          ].map((item, i) => (
            <details key={i} style={{ borderBottom: '1px solid #e0e0e0', padding: '20px 0' }}>
              <summary style={{ fontWeight: 700, fontSize: 16, cursor: 'pointer', listStyle: 'none', display: 'flex', justifyContent: 'space-between' }}>
                {item.q} <span style={{ color: '#1BA94C' }}>+</span>
              </summary>
              <p style={{ marginTop: 12, color: '#666', fontSize: 14, lineHeight: 1.7 }}>{item.a}</p>
            </details>
          ))}
        </div>
      </section>

      {/* FINAL CTA */}
      <section style={{ padding: '100px 60px', textAlign: 'center', background: 'linear-gradient(135deg, #1BA94C 0%, #0D7A35 100%)' }}>
        <h2 style={{ fontSize: 44, fontWeight: 800, color: '#fff', marginBottom: 16 }}>Ready to find your next bestseller?</h2>
        <p style={{ fontSize: 18, color: 'rgba(255,255,255,0.8)', marginBottom: 40 }}>Join hundreds of TPT sellers who use data to grow faster.</p>
        <button onClick={handleCTA} style={{ background: '#fff', color: '#1BA94C', padding: '18px 48px', borderRadius: 12, border: 'none', fontWeight: 800, fontSize: 18, cursor: 'pointer' }}>
          Start for Free Today →
        </button>
        <p style={{ marginTop: 16, color: 'rgba(255,255,255,0.6)', fontSize: 13 }}>No credit card required · Free plan available · Setup in 2 minutes</p>
      </section>

      {/* FOOTER */}
      <footer style={{ padding: '40px 60px', borderTop: '1px solid #f0f0f0', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{ background: '#1BA94C', borderRadius: 6, width: 28, height: 28, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <span style={{ color: '#fff', fontWeight: 800, fontSize: 11 }}>TPT</span>
          </div>
          <span style={{ fontWeight: 700, color: '#1a1a1a' }}>TPT Analyser</span>
        </div>
        <p style={{ color: '#999', fontSize: 13 }}>© 2026 TPT Analyser. Not affiliated with TeachersPayTeachers.</p>
      </footer>

    </div>
  )
}

const styles = {
  navLink: { color: '#555', textDecoration: 'none', fontSize: 15, fontWeight: 500 },
  navCTA: { background: '#1BA94C', color: '#fff', padding: '10px 24px', borderRadius: 8, border: 'none', fontWeight: 700, fontSize: 14, cursor: 'pointer' },
  heroCTA: { background: '#1BA94C', color: '#fff', padding: '18px 36px', borderRadius: 12, border: 'none', fontWeight: 700, fontSize: 17, cursor: 'pointer', boxShadow: '0 8px 24px rgba(27,169,76,0.3)' },
  heroSecondary: { background: '#fff', color: '#1a1a1a', padding: '18px 36px', borderRadius: 12, border: '1.5px solid #e0e0e0', fontWeight: 600, fontSize: 17, cursor: 'pointer' },
}
