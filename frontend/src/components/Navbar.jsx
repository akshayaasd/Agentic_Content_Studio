import { NavLink, Link } from 'react-router-dom'
import { useState, useEffect } from 'react'

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', onScroll)
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  return (
    <nav className="navbar" style={{
      background: scrolled
        ? 'rgba(8, 8, 16, 0.92)'
        : 'rgba(8, 8, 16, 0.5)',
      boxShadow: scrolled ? '0 1px 40px rgba(0,0,0,0.4)' : 'none',
    }}>
      <Link to="/" className="navbar-logo">
        <div className="navbar-logo-icon">✦</div>
        <span className="navbar-logo-text">
          <span>ACS</span> Studio
        </span>
      </Link>

      <ul className="navbar-nav">
        <li>
          <NavLink to="/" end>
            🏠 Home
          </NavLink>
        </li>
        <li>
          <NavLink to="/studio">
            ✦ Studio
          </NavLink>
        </li>
        <li>
          <NavLink to="/history">
            📚 History
          </NavLink>
        </li>
      </ul>

      <div className="navbar-cta">
        <Link to="/studio" className="btn-gradient" style={{ padding: '8px 20px', fontSize: '13px' }}>
          Start Creating
        </Link>
      </div>
    </nav>
  )
}
