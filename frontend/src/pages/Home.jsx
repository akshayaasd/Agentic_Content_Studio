import { Link } from 'react-router-dom'

const FEATURES = [
  {
    icon: '🤖',
    iconClass: 'feature-icon-1',
    title: 'Multi-Agent Orchestration',
    desc: 'Research, Writing, Editing, and Image agents work in concert to produce polished content automatically.',
  },
  {
    icon: '⚡',
    iconClass: 'feature-icon-2',
    title: 'Real-Time Streaming',
    desc: 'Watch your content come alive step by step via SSE streaming — no waiting, full transparency.',
  },
  {
    icon: '🎙️',
    iconClass: 'feature-icon-3',
    title: 'Voice Input (ASR)',
    desc: 'Speak your idea directly. Browser MediaRecorder captures audio, transcribed instantly by the backend.',
  },
  {
    icon: '🖼️',
    iconClass: 'feature-icon-4',
    title: 'AI Image Generation',
    desc: 'Every piece of content is paired with an AI-generated illustration tailored to your topic.',
  },
  {
    icon: '🔊',
    iconClass: 'feature-icon-5',
    title: 'Text-to-Speech',
    desc: 'Listen to your generated content via high-quality TTS audio with full playback controls.',
  },
  {
    icon: '📚',
    iconClass: 'feature-icon-6',
    title: 'Generation History',
    desc: 'Every creation is stored per session — revisit, compare, and download your past content anytime.',
  },
]

const MODEL_BADGES = [
  { name: 'Llama 3.3 70B', provider: 'Groq', color: 'rgba(251,191,36,0.15)', border: 'rgba(251,191,36,0.3)', emoji: '⚡' },
  { name: 'Mixtral 8x7B', provider: 'Groq', color: 'rgba(124,58,237,0.15)', border: 'rgba(124,58,237,0.3)', emoji: '🔮' },
  { name: 'Gemini 2.0 Flash', provider: 'Gemini', color: 'rgba(59,130,246,0.15)', border: 'rgba(59,130,246,0.3)', emoji: '✨' },
  { name: 'Gemini 1.5 Pro', provider: 'Gemini', color: 'rgba(52,211,153,0.15)', border: 'rgba(52,211,153,0.3)', emoji: '🌟' },
]

export default function Home() {
  return (
    <div className="home-page">
      {/* ── Hero ── */}
      <section className="hero">
        <div className="hero-badge">
          <div className="hero-badge-dot" />
          Multi-Agent AI Content Platform
        </div>

        <h1 className="hero-title">
          Create Content at<br />
          <span className="gradient-text">Superhuman Speed</span>
        </h1>

        <p className="hero-subtitle">
          Agentic Content Studio orchestrates specialized AI agents — Researcher,
          Writer, Editor, and Image Generator — to produce stunning content in seconds.
        </p>

        <div className="hero-actions">
          <Link to="/studio" className="btn-gradient">
            ✦ Start Creating
          </Link>
          <Link to="/history" className="btn-ghost">
            📚 View History
          </Link>
        </div>

        <div className="hero-stats">
          <div className="hero-stat">
            <div className="hero-stat-number">4</div>
            <div className="hero-stat-label">AI Agents</div>
          </div>
          <div className="hero-stat">
            <div className="hero-stat-number">2</div>
            <div className="hero-stat-label">Providers</div>
          </div>
          <div className="hero-stat">
            <div className="hero-stat-number">4</div>
            <div className="hero-stat-label">Content Tools</div>
          </div>
          <div className="hero-stat">
            <div className="hero-stat-number">∞</div>
            <div className="hero-stat-label">Possibilities</div>
          </div>
        </div>
      </section>

      {/* ── Features ── */}
      <section className="features-section">
        <div className="section-header">
          <div className="section-label">Capabilities</div>
          <h2 className="section-title">
            Everything you need to<br />
            <span className="gradient-text">create brilliantly</span>
          </h2>
          <p className="section-subtitle">
            From voice input to AI images — all in one seamless platform
          </p>
        </div>

        <div className="features-grid">
          {FEATURES.map((f, i) => (
            <div key={i} className="feature-card glass-card">
              <div className={`feature-icon ${f.iconClass}`}>
                {f.icon}
              </div>
              <h3 className="feature-title">{f.title}</h3>
              <p className="feature-desc">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── Models Showcase ── */}
      <section className="models-section">
        <div className="section-header">
          <div className="section-label">Powered By</div>
          <h2 className="section-title">
            Best-in-class <span className="gradient-text-2">AI Models</span>
          </h2>
        </div>
        <div className="models-grid">
          {MODEL_BADGES.map((m, i) => (
            <div
              key={i}
              className="model-badge glass-card"
              style={{
                background: m.color,
                border: `1px solid ${m.border}`,
              }}
            >
              <span style={{ fontSize: 24 }}>{m.emoji}</span>
              <div>
                <div style={{ fontWeight: 700, fontSize: 14 }}>{m.name}</div>
                <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>via {m.provider}</div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* ── CTA Banner ── */}
      <section style={{ padding: '60px 40px 100px', textAlign: 'center' }}>
        <div className="glass-card" style={{
          maxWidth: 680,
          margin: '0 auto',
          padding: '56px 48px',
          background: 'linear-gradient(135deg, rgba(124,58,237,0.12), rgba(59,130,246,0.08))',
          border: '1px solid rgba(124,58,237,0.25)',
          position: 'relative',
          overflow: 'hidden',
        }}>
          <div style={{
            position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 0%, rgba(124,58,237,0.15) 0%, transparent 70%)',
            pointerEvents: 'none',
          }} />
          <h2 style={{ fontSize: 36, fontWeight: 900, letterSpacing: '-0.03em', marginBottom: 16 }}>
            Ready to create?
          </h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: 32, fontSize: 17 }}>
            Jump into the Studio and let the agents do the heavy lifting.
          </p>
          <Link to="/studio" className="btn-gradient" style={{ fontSize: 17, padding: '16px 44px' }}>
            ✦ Open Studio
          </Link>
        </div>
      </section>
    </div>
  )
}
