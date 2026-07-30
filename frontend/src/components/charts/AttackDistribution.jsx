import {
  Chart as ChartJS, ArcElement, Tooltip, Legend
} from 'chart.js';
import { Doughnut } from 'react-chartjs-2';

ChartJS.register(ArcElement, Tooltip, Legend);

const COLORS = [
  '#ff4757', '#ffa502', '#ff6b81', '#eccc68', '#ff4500',
  '#a29bfe', '#74b9ff', '#fd79a8', '#00b894'
];

const LABELS = [
  'DDoS', 'BruteForce', 'SQLInjection', 'Malware', 'Ransomware',
  'Phishing', 'PortScan', 'Botnet', 'Normal'
];

export default function AttackDistribution({ data = [] }) {
  const sortedData = [...data].sort((a, b) => b.count - a.count);

  const chartData = {
    labels: sortedData.map(d => d.attack_type),
    datasets: [{
      data:            sortedData.map(d => d.count),
      backgroundColor: sortedData.map((d, i) => {
        const idx = LABELS.indexOf(d.attack_type);
        return (COLORS[idx] || COLORS[i % COLORS.length]) + 'cc';
      }),
      borderColor: sortedData.map((d, i) => {
        const idx = LABELS.indexOf(d.attack_type);
        return COLORS[idx] || COLORS[i % COLORS.length];
      }),
      borderWidth: 2,
      hoverOffset: 8,
    }],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    cutout: '65%',
    plugins: {
      legend: {
        position: 'right',
        labels: {
          color: '#8892a4',
          font: { size: 12, family: 'Inter' },
          padding: 12,
          usePointStyle: true,
          pointStyleWidth: 8,
        },
      },
      tooltip: {
        backgroundColor: '#111b30',
        borderColor: 'rgba(0,212,255,0.3)',
        borderWidth: 1,
        titleColor: '#e2e8f0',
        bodyColor: '#8892a4',
        callbacks: {
          label: (ctx) => {
            const total = ctx.dataset.data.reduce((a, b) => a + b, 0);
            const pct   = ((ctx.parsed / total) * 100).toFixed(1);
            return ` ${ctx.label}: ${ctx.parsed.toLocaleString()} (${pct}%)`;
          }
        }
      },
    },
  };

  if (!data.length) return (
    <div className="empty-state">No threat data yet</div>
  );

  return <Doughnut data={chartData} options={options} />;
}
