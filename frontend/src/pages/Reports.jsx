import { useEffect, useState } from 'react';
import Navbar from '../components/Navbar';
import AttackDistribution from '../components/charts/AttackDistribution';
import ThreatTrend from '../components/charts/ThreatTrend';
import SourceIPChart from '../components/charts/SourceIPChart';
import PortAnalysis from '../components/charts/PortAnalysis';
import { reportsAPI } from '../api/client';
import { BarChart3, TrendingUp, Globe, Layers } from 'lucide-react';

export default function Reports() {
  const [distribution, setDist]  = useState([]);
  const [trend, setTrend]        = useState([]);
  const [topIPs, setTopIPs]      = useState([]);
  const [topPorts, setTopPorts]  = useState([]);
  const [trendDays, setDays]     = useState(7);
  const [loading, setLoading]    = useState(true);

  useEffect(() => {
    const fetchAll = async () => {
      setLoading(true);
      try {
        const [d, t, ip, p] = await Promise.all([
          reportsAPI.attackDistribution(),
          reportsAPI.trend(trendDays),
          reportsAPI.topIPs(10),
          reportsAPI.topPorts(10),
        ]);
        setDist(d.data);
        setTrend(t.data);
        setTopIPs(ip.data);
        setTopPorts(p.data);
      } catch (e) { console.error(e); }
      finally { setLoading(false); }
    };
    fetchAll();
  }, [trendDays]);

  return (
    <>
      <div className="cyber-bg" />
      <Navbar title="Analytics & Reports" subtitle="Historical threat intelligence" />

      <div className="page-content" style={{ position: 'relative', zIndex: 1 }}>
        <div className="page-header">
          <div>
            <h2 className="page-title">Reports</h2>
            <p className="page-subtitle">Comprehensive analysis of detected threats and network patterns</p>
          </div>
        </div>

        {/* Row 1: Distribution + Trend */}
        <div className="charts-grid" style={{ marginBottom: 24 }}>
          <div className="glass-card chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <Layers size={15} style={{ color: 'var(--accent-blue)' }} />
                  Attack Distribution
                </div>
                <div className="chart-subtitle">Threat type breakdown</div>
              </div>
              <span className="chart-badge">{distribution.length} types</span>
            </div>
            <div style={{ height: 300 }}>
              {loading ? <div className="loading-spinner"><div className="spinner" /></div>
                       : <AttackDistribution data={distribution} />}
            </div>
          </div>

          <div className="glass-card chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <TrendingUp size={15} style={{ color: 'var(--accent-green)' }} />
                  Threat Trends
                </div>
              </div>
              <select
                id="select-trend-days"
                className="select-field"
                style={{ minWidth: 120 }}
                value={trendDays}
                onChange={e => setDays(Number(e.target.value))}
              >
                <option value={7}>Last 7 Days</option>
                <option value={14}>Last 14 Days</option>
                <option value={30}>Last 30 Days</option>
              </select>
            </div>
            <div style={{ height: 300 }}>
              {loading ? <div className="loading-spinner"><div className="spinner" /></div>
                       : <ThreatTrend data={trend} />}
            </div>
          </div>
        </div>

        {/* Row 2: Source IPs + Ports */}
        <div className="charts-grid" style={{ marginBottom: 24 }}>
          <div className="glass-card chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <Globe size={15} style={{ color: '#ff4757' }} />
                  Top Source IPs
                </div>
                <div className="chart-subtitle">Most active attackers</div>
              </div>
              <span className="chart-badge">Top 10</span>
            </div>
            <div style={{ height: 300 }}>
              {loading ? <div className="loading-spinner"><div className="spinner" /></div>
                       : <SourceIPChart data={topIPs} />}
            </div>
          </div>

          <div className="glass-card chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <BarChart3 size={15} style={{ color: '#a29bfe' }} />
                  Port Threat Distribution
                </div>
                <div className="chart-subtitle">Most targeted ports</div>
              </div>
              <span className="chart-badge">Top 10</span>
            </div>
            <div style={{ height: 300 }}>
              {loading ? <div className="loading-spinner"><div className="spinner" /></div>
                       : <PortAnalysis data={topPorts} />}
            </div>
          </div>
        </div>

        {/* Summary Tables */}
        <div className="reports-grid">
          {/* Top IPs list */}
          <div className="glass-card chart-card">
            <div className="chart-header">
              <div className="chart-title">Top Attacker IPs</div>
            </div>
            {topIPs.map((ip, i) => (
              <div key={ip.ip} className="top-ip-item">
                <div className={`rank-badge ${i < 3 ? 'top3' : ''}`}>{i + 1}</div>
                <div>
                  <div className="ip-text">{ip.ip}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 2 }}>
                    {ip.attack_types?.join(', ')}
                  </div>
                </div>
                <span className="ip-count">{ip.count}</span>
              </div>
            ))}
          </div>

          {/* Top Ports list */}
          <div className="glass-card chart-card">
            <div className="chart-header">
              <div className="chart-title">Top Target Ports</div>
            </div>
            {topPorts.map((p, i) => (
              <div key={`${p.port}-${p.protocol}`} className="top-port-item">
                <div className={`rank-badge ${i < 3 ? 'top3' : ''}`}>{i + 1}</div>
                <div>
                  <div className="ip-text">Port {p.port}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 2 }}>{p.protocol}</div>
                </div>
                <span className="ip-count">{p.count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </>
  );
}
