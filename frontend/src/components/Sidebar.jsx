import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard, ShieldAlert, BarChart3,
  Bell, LogOut, Shield, Activity
} from 'lucide-react';

const navItems = [
  { path: '/dashboard', label: 'Dashboard',   Icon: LayoutDashboard },
  { path: '/threats',   label: 'Threats',     Icon: ShieldAlert      },
  { path: '/reports',   label: 'Reports',     Icon: BarChart3        },
  { path: '/alerts',    label: 'Alerts',      Icon: Bell             },
];

export default function Sidebar({ unreadAlerts = 0 }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <div className="logo-icon">🛡️</div>
        <div className="logo-text">
          <span className="logo-title">CyberShield</span>
          <span className="logo-sub">AI Threat Detection</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        {navItems.map(({ path, label, Icon }) => (
          <NavLink
            key={path}
            to={path}
            id={`nav-${label.toLowerCase()}`}
            className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
          >
            <Icon size={18} />
            {label}
            {label === 'Alerts' && unreadAlerts > 0 && (
              <span className="nav-badge">{unreadAlerts > 99 ? '99+' : unreadAlerts}</span>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="user-info">
          <div className="user-avatar">{user?.username?.[0]?.toUpperCase() || 'A'}</div>
          <div>
            <div className="user-name">{user?.username || 'Admin'}</div>
            <div className="user-role">{user?.role || 'admin'}</div>
          </div>
        </div>
        <button className="logout-btn" onClick={handleLogout} id="btn-logout">
          <LogOut size={14} />
          Sign Out
        </button>
      </div>
    </aside>
  );
}
