import { useEffect, useState, useCallback } from 'react';
import Navbar from '../components/Navbar';
import KPICard from '../components/KPICard';
import LiveFeed from '../components/LiveFeed';
import AttackDistribution from '../components/charts/AttackDistribution';
import ThreatTrend from '../components/charts/ThreatTrend';
import SourceIPChart from '../components/charts/SourceIPChart';
import PortAnalysis from '../components/charts/PortAnalysis';
import { useWebSocket } from '../hooks/useWebSocket';
import { dashboardAPI, reportsAPI, alertsAPI } from '../api/client';
import {
  Activity, Shield, ShieldAlert, AlertTriangle,
  Server, Zap
} from 'lucide-react';

const REFRESH_INTERVAL = 20000;

export default function Dashboard() {
  const [stats, setStats]         = useState(null);
  const [distribution, setDist]   = useState([]);
  const [trend, setTrend]         = useState([]);
  const [topIPs, setTopIPs]       = useState([]);
  const [topPorts, setTopPorts]   = useState([]);
  const [unread, setUnread]       = useState(0);
  const [loading, setLoading]     = useState(true);
  const [lastRefresh, setLast]    = useState(null);

  const { packets, connected, threatCount } = useWebSocket();

  const fetchAll = useCallback(async () => {
    try {
      const [statsRes, distRes, trendRes, ipRes, portRes, alertRes] = await Promise.all([
        dashboardAPI.getStats(),
        reportsAPI.attackDistribution(),
        reportsAPI.trend(7),
        reportsAPI.topIPs(8),
        reportsAPI.topPorts(8),
        alertsAPI.list({ unread_only: true, page_size: 1 }),
      ]);
      setStats(statsRes.data);
      setDist(distRes.data);
      setTrend(trendRes.data);
      setTopIPs(ipRes.data);
      setTopPorts(portRes.data);
      setUnread(alertRes.data?.unread_count || 0);
      setLast(new Date());
    } catch (err) {
      console.error('[Dashboard] Fetch error:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAll();
    const interval = setInterval(fetchAll, REFRESH_INTERVAL);
    return () => clearInterval(interval);
  }, [fetchAll]);

  const kpiCards = [
    { icon: Server,      label: 'Total Packets',      value: stats?.total_packets,      colorClass: 'blue'   },
    { icon: Shield,      label: 'Safe Traffic',        value: stats?.safe_traffic,        colorClass: 'green'  },
    { icon: ShieldAlert, label: 'Threats Detected',   value: stats?.threats_detected,    colorClass: 'red'    },
    { icon: AlertTriangle, label: 'High-Risk Attacks',value: stats?.high_risk_attacks,   colorClass: 'orange' },
  ];

  return (
    <>
      <div className="cyber-bg" />
      <Navbar
        title="Security Dashboard"
        subtitle={lastRefresh ? `Last updated: ${lastRefresh.toLocaleTimeString()}` : 'Loading...'}
        wsConnected={connected}
        unreadAlerts={unread}
        onRefresh={fetchAll}
      />

      <div className="page-content" style={{ position: 'relative', zIndex: 1 }}>
        {/* KPI Cards */}
        <div className="kpi-grid">
          {kpiCards.map(card => (
            <KPICard key={card.label} {...card} />
          ))}
        </div>

        {/* Threat Rate Banner */}
        {stats && (
          <div style={{
            display: 'flex', gap: 12, marginBottom: 24, flexWrap: 'wrap'
          }}>
            <div className="glass-card" style={{ padding: '12px 20px', display: 'flex', alignItems: 'center', gap: 10, flex: 1 }}>
              <Zap size={16} style={{ color: 'var(--accent-blue)' }} />
              <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>Threat Rate</span>
              <span style={{ fontWeight: 700, color: stats.threat_rate > 30 ? 'var(--severity-high)' : 'var(--accent-green)', marginLeft: 'auto' }}>
                {stats.threat_rate}%
              </span>
            </div>
            <div className="glass-card" style={{ padding: '12px 20px', display: 'flex', alignItems: 'center', gap: 10, flex: 1 }}>
              <Activity size={16} style={{ color: 'var(--accent-green)' }} />
              <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>Live Threats (session)</span>
              <span style={{ fontWeight: 700, color: threatCount > 0 ? 'var(--severity-high)' : 'var(--accent-green)', marginLeft: 'auto' }}>
                {threatCount}
              </span>
            </div>
            <div className="glass-card" style={{ padding: '12px 20px', display: 'flex', alignItems: 'center', gap: 10, flex: 1 }}>
              <Server size={16} style={{ color: '#f59e0b' }} />
              <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>Critical Threats</span>
              <span style={{ fontWeight: 700, color: '#f59e0b', marginLeft: 'auto' }}>
                {stats.critical_attacks}
              </span>
            </div>
          </div>
        )}

        {/* Charts Row 1 */}
        <div className="charts-grid">
          <div className="glass-card chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title">Attack Type Distribution</div>
                <div className="chart-subtitle">Breakdown by attack category</div>
              </div>
              <span className="chart-badge">{distribution.length} types</span>
            </div>
            <div style={{ height: 260 }}>
              {loading ? <div className="loading-spinner"><div className="spinner" /></div>
                       : <AttackDistribution data={distribution} />}
            </div>
          </div>

          <div className="glass-card chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title">Threat Trends</div>
                <div className="chart-subtitle">Last 7 days</div>
              </div>
              <span className="chart-badge">7 days</span>
            </div>
            <div style={{ height: 260 }}>
              {loading ? <div className="loading-spinner"><div className="spinner" /></div>
                       : <ThreatTrend data={trend} />}
            </div>
          </div>
        </div>

        {/* Charts Row 2 */}
        <div className="charts-grid" style={{ marginBottom: 24 }}>
          <div className="glass-card chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title">Source IP Analysis</div>
                <div className="chart-subtitle">Top attacker IPs</div>
              </div>
              <span className="chart-badge">Top 8</span>
            </div>
            <div style={{ height: 260 }}>
              {loading ? <div className="loading-spinner"><div className="spinner" /></div>
                       : <SourceIPChart data={topIPs} />}
            </div>
          </div>

          <div className="glass-card chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title">Destination Port Analysis</div>
                <div className="chart-subtitle">Most targeted ports</div>
              </div>
              <span className="chart-badge">Top 8</span>
            </div>
            <div style={{ height: 260 }}>
              {loading ? <div className="loading-spinner"><div className="spinner" /></div>
                       : <PortAnalysis data={topPorts} />}
            </div>
          </div>
        </div>

        {/* Live Feed */}
        <LiveFeed packets={packets} connected={connected} />
      </div>
    </>
  );
}
