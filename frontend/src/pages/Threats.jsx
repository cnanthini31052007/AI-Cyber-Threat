import { useEffect, useState, useCallback } from 'react';
import Navbar from '../components/Navbar';
import { SeverityBadge, AttackBadge } from '../components/ThreatBadge';
import { threatsAPI } from '../api/client';
import { Search, Filter, CheckCircle, AlertTriangle } from 'lucide-react';
import { format } from 'date-fns';

const ATTACK_TYPES = ['', 'DDoS', 'BruteForce', 'SQLInjection', 'Malware',
                      'Ransomware', 'Phishing', 'PortScan', 'Botnet'];
const SEVERITIES   = ['', 'Low', 'Medium', 'High', 'Critical'];

export default function Threats() {
  const [data, setData]         = useState({ items: [], total: 0, total_pages: 1 });
  const [page, setPage]         = useState(1);
  const [search, setSearch]     = useState('');
  const [attackType, setAttack] = useState('');
  const [severity, setSeverity] = useState('');
  const [loading, setLoading]   = useState(true);
  const [resolving, setResolving] = useState(null);

  const fetchThreats = useCallback(async () => {
    setLoading(true);
    try {
      const params = { page, page_size: 20 };
      if (search)     params.search      = search;
      if (attackType) params.attack_type = attackType;
      if (severity)   params.severity    = severity;
      const res = await threatsAPI.list(params);
      setData(res.data);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }, [page, search, attackType, severity]);

  useEffect(() => { fetchThreats(); }, [fetchThreats]);
  useEffect(() => { setPage(1); }, [search, attackType, severity]);

  const handleResolve = async (id) => {
    setResolving(id);
    try {
      await threatsAPI.resolve(id);
      fetchThreats();
    } catch {}
    finally { setResolving(null); }
  };

  const renderPagination = () => {
    const pages = [];
    const maxVisible = 5;
    let start = Math.max(1, page - Math.floor(maxVisible / 2));
    let end   = Math.min(data.total_pages, start + maxVisible - 1);
    if (end - start < maxVisible - 1) start = Math.max(1, end - maxVisible + 1);

    for (let i = start; i <= end; i++) {
      pages.push(
        <button key={i} className={`page-btn ${i === page ? 'active' : ''}`} onClick={() => setPage(i)}>
          {i}
        </button>
      );
    }
    return pages;
  };

  return (
    <>
      <div className="cyber-bg" />
      <Navbar title="Threat Intelligence" subtitle={`${data.total.toLocaleString()} threats found`} />

      <div className="page-content" style={{ position: 'relative', zIndex: 1 }}>
        <div className="page-header">
          <div>
            <h2 className="page-title">Threat Log</h2>
            <p className="page-subtitle">All detected network threats with AI classification</p>
          </div>
          <button className="btn btn-primary" onClick={fetchThreats} id="btn-refresh-threats">
            <Filter size={14} /> Refresh
          </button>
        </div>

        {/* Filter Bar */}
        <div className="filter-bar">
          <div className="input-with-icon" style={{ flex: 2, position: 'relative' }}>
            <Search size={15} className="input-icon" style={{ left: 12, top: '50%', transform: 'translateY(-50%)', position: 'absolute', color: 'var(--text-muted)' }} />
            <input
              id="input-search-threats"
              type="text"
              className="input-field"
              placeholder="Search IP addresses, attack types..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              style={{ paddingLeft: 40 }}
            />
          </div>
          <select
            id="select-attack-type"
            className="select-field"
            value={attackType}
            onChange={e => setAttack(e.target.value)}
          >
            <option value="">All Attack Types</option>
            {ATTACK_TYPES.filter(Boolean).map(t => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
          <select
            id="select-severity"
            className="select-field"
            value={severity}
            onChange={e => setSeverity(e.target.value)}
          >
            <option value="">All Severities</option>
            {SEVERITIES.filter(Boolean).map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>

        {/* Table */}
        <div className="glass-card" style={{ overflow: 'hidden', padding: 0 }}>
          <div className="threats-table-wrapper">
            <table className="threats-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Timestamp</th>
                  <th>Source IP</th>
                  <th>Dest IP</th>
                  <th>Port</th>
                  <th>Protocol</th>
                  <th>Attack Type</th>
                  <th>Severity</th>
                  <th>Confidence</th>
                  <th>Model</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr><td colSpan={12}><div className="loading-spinner"><div className="spinner" /></div></td></tr>
                ) : data.items.length === 0 ? (
                  <tr><td colSpan={12}><div className="empty-state"><AlertTriangle size={32} style={{ color: 'var(--text-muted)' }} />No threats found</div></td></tr>
                ) : (
                  data.items.map((t, idx) => (
                    <tr key={t.id} id={`threat-row-${t.id}`}>
                      <td style={{ color: 'var(--text-muted)' }}>{(page - 1) * 20 + idx + 1}</td>
                      <td style={{ color: 'var(--text-secondary)', fontSize: 11 }}>
                        {format(new Date(t.timestamp), 'MMM dd HH:mm:ss')}
                      </td>
                      <td>{t.source_ip}</td>
                      <td>{t.destination_ip}</td>
                      <td style={{ color: 'var(--accent-blue)' }}>{t.destination_port}</td>
                      <td style={{ color: 'var(--text-secondary)' }}>{t.protocol}</td>
                      <td><AttackBadge type={t.attack_type} /></td>
                      <td><SeverityBadge severity={t.severity} /></td>
                      <td>
                        <div className="confidence-bar">
                          <div className="confidence-bar-bg">
                            <div className="confidence-bar-fill" style={{ width: `${(t.confidence_score * 100).toFixed(0)}%` }} />
                          </div>
                          <span style={{ fontSize: 11, color: 'var(--accent-blue)', minWidth: 36 }}>
                            {(t.confidence_score * 100).toFixed(0)}%
                          </span>
                        </div>
                      </td>
                      <td style={{ fontSize: 11, color: 'var(--text-muted)' }}>{t.ml_model}</td>
                      <td>
                        {t.is_resolved
                          ? <span style={{ color: 'var(--accent-green)', fontSize: 12, display: 'flex', alignItems: 'center', gap: 4 }}><CheckCircle size={12} /> Resolved</span>
                          : <span style={{ color: 'var(--severity-medium)', fontSize: 12 }}>Active</span>
                        }
                      </td>
                      <td>
                        {!t.is_resolved && (
                          <button
                            id={`btn-resolve-${t.id}`}
                            className="btn btn-secondary"
                            style={{ padding: '4px 10px', fontSize: 11 }}
                            onClick={() => handleResolve(t.id)}
                            disabled={resolving === t.id}
                          >
                            {resolving === t.id ? '...' : 'Resolve'}
                          </button>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="pagination">
            <span className="pagination-info">
              Showing {Math.min((page - 1) * 20 + 1, data.total)}–{Math.min(page * 20, data.total)} of {data.total.toLocaleString()} threats
            </span>
            <div className="pagination-controls">
              <button className="page-btn" onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>‹</button>
              {renderPagination()}
              <button className="page-btn" onClick={() => setPage(p => Math.min(data.total_pages, p + 1))} disabled={page === data.total_pages}>›</button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
