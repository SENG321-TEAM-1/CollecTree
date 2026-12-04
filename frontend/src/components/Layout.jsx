import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import { USE_MOCKS } from '../api/client';
import { useAuth } from '../auth/authContext';

const NAV_ITEMS = [
  { to: '/collection', label: 'My Collection' },
  { to: '/collection/new', label: 'Add Item' },
  { to: '/portfolio', label: 'Portfolio' },
  { to: '/offers', label: 'My Offers' },
  { to: '/messages', label: 'Messages' },
  { to: '/users/berke_diecast', label: 'Explore' },
];

export function Layout() {
  const { isAuthenticated, user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate('/login', { replace: true });
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <Link to="/collection" className="brand">
            <span className="brand-badge">CT</span>
            <span>CollecTree</span>
          </Link>

          <nav className="topnav" aria-label="Primary navigation">
            {NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === '/collection'}
                className={({ isActive }) =>
                  isActive ? 'nav-link nav-link-active' : 'nav-link'
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className="topbar-actions">
            {USE_MOCKS && (
              <span className="badge badge-mock" title="Serving mock data from src/api/mockData.js">
                Mock API
              </span>
            )}

            {isAuthenticated ? (
              <>
                <span className="user-pill">@{user?.username || 'collector'}</span>
                <button type="button" className="btn btn-secondary" onClick={handleLogout}>
                  Log out
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="btn btn-secondary">
                  Log in
                </Link>
                <Link to="/register" className="btn btn-primary">
                  Register
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main className="main-content">
        <Outlet />
      </main>

      <footer className="footer">
        <span>CollecTree — Diecast Collector Portfolio &amp; Social Trading</span>
        <span>All prices in TRY. Payment and delivery are handled outside the platform.</span>
      </footer>
    </div>
  );
}
