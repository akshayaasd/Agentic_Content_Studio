import { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import HistoryCard from '../components/HistoryCard'

function getSessionId() {
  return localStorage.getItem('acs_session_id') || ''
}

export default function History() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const sessionId = useRef(getSessionId())

  const fetchHistory = async () => {
    setLoading(true)
    setError(null)
    try {
      const sid = sessionId.current
      const url = sid ? `/api/history?session_id=${sid}` : '/api/history'
      const res = await axios.get(url)
      setItems(res.data?.items || [])
    } catch (err) {
      console.error(err)
      setError('Unable to load history at this time. Please try again later.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchHistory()
  }, [])

  const handleDelete = (deletedId) => {
    setItems(prev => prev.filter(item => item.id !== deletedId))
  }

  return (
    <div className="history-page">
      <div className="history-header">
        <div>
          <h1 className="history-title">
            📚 <span className="gradient-text">Generation History</span>
          </h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: 6, fontSize: 15 }}>
            {items.length > 0
              ? `${items.length} creation${items.length !== 1 ? 's' : ''} in your session`
              : 'Your content generations appear here'}
          </p>
        </div>
        <button
          className="btn-ghost"
          onClick={fetchHistory}
          disabled={loading}
          style={{ flexShrink: 0 }}
        >
          {loading ? <span className="spinner" /> : '↻'} Refresh
        </button>
      </div>

      {error && (
        <div style={{
          padding: '20px 24px',
          borderRadius: 12,
          background: 'rgba(239,68,68,0.08)',
          border: '1px solid rgba(239,68,68,0.2)',
          color: '#fca5a5',
          marginBottom: 24,
          fontSize: 14,
        }}>
          ⚠️ {error}
        </div>
      )}

      {loading ? (
        <div className="history-grid">
          {[1, 2, 3, 4, 5, 6].map(i => (
            <div key={i} className="glass-card" style={{ padding: 24, height: 200 }}>
              <div className="skeleton" style={{ height: 20, width: '60%', marginBottom: 12 }} />
              <div className="skeleton" style={{ height: 14, width: '90%', marginBottom: 8 }} />
              <div className="skeleton" style={{ height: 14, width: '75%', marginBottom: 8 }} />
              <div className="skeleton" style={{ height: 14, width: '50%', marginBottom: 32 }} />
              <div className="skeleton" style={{ height: 1, marginBottom: 16 }} />
              <div className="skeleton" style={{ height: 14, width: '40%' }} />
            </div>
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="history-grid">
          <div className="history-empty">
            <span className="history-empty-icon">📭</span>
            <h3 style={{ fontSize: 22, fontWeight: 700, marginBottom: 10 }}>No history yet</h3>
            <p style={{ fontSize: 15, maxWidth: 340, margin: '0 auto' }}>
              Head to the Studio, generate some content, and it'll appear here.
            </p>
            <a href="/studio" className="btn-gradient" style={{ marginTop: 28, display: 'inline-flex', padding: '12px 28px' }}>
              ✦ Open Studio
            </a>
          </div>
        </div>
      ) : (
        <div className="history-grid">
          {items.map(item => (
            <HistoryCard key={item.id} item={item} onDelete={handleDelete} />
          ))}
        </div>
      )}
    </div>
  )
}
