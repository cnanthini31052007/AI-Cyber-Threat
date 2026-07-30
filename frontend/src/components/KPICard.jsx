export default function KPICard({ icon: Icon, label, value, colorClass, change, changeDir }) {
  const formatted = typeof value === 'number'
    ? value >= 1000 ? `${(value / 1000).toFixed(1)}K` : value.toLocaleString()
    : value ?? '—';

  return (
    <div className={`glass-card kpi-card ${colorClass}`}>
      <div className="kpi-header">
        <div className={`kpi-icon ${colorClass}`}>
          {Icon && <Icon size={22} />}
        </div>
      </div>
      <div className={`kpi-value ${colorClass}`}>{formatted}</div>
      <div className="kpi-label">{label}</div>
      {change !== undefined && (
        <div className={`kpi-change ${changeDir || 'up'}`}>
          {changeDir === 'down' ? '↓' : '↑'} {Math.abs(change)}% from last hour
        </div>
      )}
    </div>
  );
}
