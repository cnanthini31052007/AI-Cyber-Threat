import { Bell, RefreshCw, Wifi, WifiOff } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export default function Navbar({ title, subtitle, wsConnected, unreadAlerts, onRefresh }) {
  const navigate = useNavigate();

  return (
    <header className="navbar">
      <div className="navbar-left">
        <h1 className="navbar-title">{title}</h1>
        {subtitle && <p className="navbar-sub">{subtitle}</p>}
      </div>

      <div className="navbar-right">
        <div className={`live-indicator ${wsConnected ? '' : 'disconnected'}`}
             style={!wsConnected ? { borderColor: 'rgba(239,68,68,0.3)', color: '#ef4444', background: 'rgba(239,68,68,0.08)' } : {}}>
          {wsConnected
            ? <><span className="live-dot" />LIVE</>
            : <><WifiOff size={12} />OFFLINE</>
          }
        </div>

        {onRefresh && (
          <button className="icon-btn" onClick={onRefresh} title="Refresh" id="btn-refresh">
            <RefreshCw size={16} />
          </button>
        )}

        <button
          className="icon-btn"
          onClick={() => navigate('/alerts')}
          title="Alerts"
          id="btn-alerts-nav"
        >
          <Bell size={16} />
          {unreadAlerts > 0 && <span className="badge">{unreadAlerts > 9 ? '9+' : unreadAlerts}</span>}
        </button>
      </div>
    </header>
  );
}
