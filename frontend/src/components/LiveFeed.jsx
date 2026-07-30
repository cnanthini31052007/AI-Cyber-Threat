import { useRef, useEffect } from 'react';
import { SeverityBadge, AttackBadge } from './ThreatBadge';
import { Activity } from 'lucide-react';

function formatBytes(bytes) {
  if (!bytes) return '0 B/s';
  if (bytes >= 1_000_000) return `${(bytes / 1_000_000).toFixed(1)} MB/s`;
  if (bytes >= 1_000)     return `${(bytes / 1_000).toFixed(1)} KB/s`;
  return `${bytes} B/s`;
}

export default function LiveFeed({ packets, connected }) {
  const tableRef = useRef(null);
  const prevLen  = useRef(0);

  useEffect(() => {
    // Flash new row
    if (packets.length > prevLen.current && tableRef.current) {
      const firstRow = tableRef.current.querySelector('tbody tr:first-child');
      if (firstRow) {
        firstRow.classList.remove('feed-row-new');
        void firstRow.offsetWidth;
        firstRow.classList.add('feed-row-new');
      }
    }
    prevLen.current = packets.length;
  }, [packets.length]);

  return (
    <div className="glass-card live-feed">
      <div className="chart-header" style={{ padding: '16px 20px 0' }}>
        <div>
          <div className="chart-title" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <Activity size={16} style={{ color: 'var(--accent-green)' }} />
            Live Traffic Feed
          </div>
          <div className="chart-subtitle">Real-time packet analysis stream</div>
        </div>
        <span className={`chart-badge`}
          style={!connected
            ? { borderColor: 'rgba(239,68,68,0.3)', color: '#ef4444', background: 'rgba(239,68,68,0.1)' }
            : {}}>
          {connected ? `${packets.length} packets` : 'Disconnected'}
        </span>
      </div>

      <div style={{ overflowX: 'auto', maxHeight: 340, overflowY: 'auto' }}>
        <table className="feed-table" ref={tableRef}>
          <thead>
            <tr>
              <th>Source IP</th>
              <th>Dest IP</th>
              <th>Port</th>
              <th>Protocol</th>
              <th>Size</th>
              <th>Byte Rate</th>
              <th>Attack Type</th>
              <th>Severity</th>
              <th>Confidence</th>
            </tr>
          </thead>
          <tbody>
            {packets.length === 0 ? (
              <tr>
                <td colSpan={9} style={{ textAlign: 'center', color: 'var(--text-muted)', padding: 32 }}>
                  {connected ? 'Waiting for traffic...' : 'Connecting to live feed...'}
                </td>
              </tr>
            ) : (
              packets.map((pkt, idx) => (
                <tr key={pkt._id} className={pkt.is_threat ? 'threat-row' : ''}>
                  <td>{pkt.source_ip}</td>
                  <td>{pkt.destination_ip}</td>
                  <td>{pkt.destination_port}</td>
                  <td>{pkt.protocol}</td>
                  <td>{pkt.packet_size} B</td>
                  <td>{formatBytes(pkt.byte_rate)}</td>
                  <td><AttackBadge type={pkt.attack_type} /></td>
                  <td><SeverityBadge severity={pkt.severity} /></td>
                  <td style={{ color: 'var(--accent-blue)', fontWeight: 600 }}>
                    {pkt.confidence}%
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
