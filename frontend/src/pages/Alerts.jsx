import { useEffect, useState, useCallback } from 'react';
import Navbar from '../components/Navbar';
import { SeverityBadge } from '../components/ThreatBadge';
import { alertsAPI } from '../api/client';
import { Bell, BellOff, CheckCheck, ShieldAlert, AlertTriangle, Info } from 'lucide-react';
import { format, formatDistanceToNow } from 'date-fns';

const SEVERITY_ICONS = {
  Critical: ShieldAlert,
  High:     AlertTriangle,
  Medium:   AlertTriangle,
  Low:      Info,
};

export default function Alerts() {
  const [alerts, setAlerts]       = useState([]);
  const [total, setTotal]         = useState(0);
  const [unread, setUnread]       = useState(0);
  const [page, setPage]           = useState(1);
  const [unreadOnly, setUnreadOnly] = useState(false);
  const [loading, setLoading]     = useState(true);
  const [markingAll, setMarkingAll] = useState(false);

  const fetchAlerts = useCallback(async () => {
    setLoading(true);
    try {
      const res = await alertsAPI.list({ page, page_size: 25, unread_only: unreadOnly });
      setAlerts(res.data.items);
      setTotal(res.data.total);
      setUnread(res.data.unread_count);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }, [page, unreadOnly]);

  useEffect(() => { fetchAlerts(); }, [fetchAlerts]);
  useEffect(() => { setPage(1); }, [unreadOnly]);

  const handleMarkRead = async (id) => {
    try {
      await alertsAPI.markRead(id);
      setAlerts(prev => prev.map(a => a.id === id ? { ...a, is_read: true } : a));
      setUnread(u => Math.max(0, u - 1));
    } catch {}
  };

  const handleMarkAllRead = async () => {
    setMarkingAll(true);
    try {
      await alertsAPI.markAllRead();
      setAlerts(prev => prev.map(a => ({ ...a, is_read: true })));
      setUnread(0);
    } catch {}
    finally { setMarkingAll(false); }
  };

  return (
    <>
      <div className="cyber-bg" />
      <Navbar title="Alert Center" subtitle={`${unread} unread alerts`} unreadAlerts={unread} />

      <div className="page-content" style={{ position: 'relative', zIndex: 1 }}>
        <div className="page-header">
          <div>
            <h2 className="page-title">Security Alerts</h2>
            <p className="page-subtitle">Real-time threat notifications and alert history</p>
          </div>
          <div style={{ display: 'flex', gap: 10 }}>
            <button
              id="btn-toggle-unread"
              className={`btn ${unreadOnly ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setUnreadOnly(v => !v)}
            >
              {unreadOnly ? <Bell size={14} /> : <BellOff size={14} />}
              {unreadOnly ? 'Unread' : 'All Alerts'}
            </button>
            {unread > 0 && (
              <button
                id="btn-mark-all-read"
                className="btn btn-secondary"
                onClick={handleMarkAllRead}
                disabled={markingAll}
              >
                <CheckCheck size={14} />
                {markingAll ? 'Marking...' : 'Mark All Read'}
              </button>
            )}
          </div>
        </div>

        {/* Stats */}
        <div style={{ display: 'flex', gap: 12, marginBottom: 20 }}>
          {[
            { label: 'Total Alerts', value: total, color: 'var(--accent-blue)' },
            { label: 'Unread',       value: unread, color: 'var(--severity-high)' },
            { label: 'Read',         value: total - unread, color: 'var(--accent-green)' },
          ].map(s => (
            <div key={s.label} className="glass-card" style={{ padding: '12px 20px', flex: 1, textAlign: 'center' }}>
              <div style={{ fontSize: 24, fontWeight: 800, color: s.color }}>{s.value}</div>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 4 }}>{s.label}</div>
            </div>
          ))}
        </div>

        {/* Alert List */}
        <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
          {loading ? (
            <div className="loading-spinner"><div className="spinner" /></div>
          ) : alerts.length === 0 ? (
            <div className="empty-state">
              <Bell size={40} style={{ color: 'var(--text-muted)' }} />
              <p>No alerts found</p>
            </div>
          ) : (
            alerts.map(alert => {
              const Icon = SEVERITY_ICONS[alert.severity] || Info;
              return (
                <div
                  key={alert.id}
                  id={`alert-item-${alert.id}`}
                  className={`alert-item ${alert.severity} ${!alert.is_read ? 'unread' : ''}`}
                  onClick={() => !alert.is_read && handleMarkRead(alert.id)}
                >
                  <div className={`alert-icon ${alert.severity}`}>
                    <Icon size={18} />
                  </div>
                  <div className="alert-content">
                    <div className="alert-message">{alert.message}</div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginTop: 6 }}>
                      <SeverityBadge severity={alert.severity} />
                      <span className="alert-time">
                        {formatDistanceToNow(new Date(alert.timestamp), { addSuffix: true })}
                      </span>
                      <span className="alert-time">·</span>
                      <span className="alert-time">
                        {format(new Date(alert.timestamp), 'MMM dd, HH:mm')}
                      </span>
                    </div>
                  </div>
                  {!alert.is_read && <div className="unread-dot" />}
                </div>
              );
            })
          )}
        </div>

        {/* Load More */}
        {alerts.length < total && (
          <div style={{ display: 'flex', justifyContent: 'center', marginTop: 16 }}>
            <button
              id="btn-load-more-alerts"
              className="btn btn-secondary"
              onClick={() => setPage(p => p + 1)}
            >
              Load More
            </button>
          </div>
        )}
      </div>
    </>
  );
}
