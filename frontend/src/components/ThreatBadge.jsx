export function SeverityBadge({ severity }) {
  if (!severity) return null;
  return <span className={`severity-badge ${severity}`}>{severity}</span>;
}

export function AttackBadge({ type }) {
  if (!type) return null;
  return <span className={`attack-badge ${type}`}>{type}</span>;
}
