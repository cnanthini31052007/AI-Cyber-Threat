import {
  Chart as ChartJS, CategoryScale, LinearScale,
  BarElement, Title, Tooltip, Legend
} from 'chart.js';
import { Bar } from 'react-chartjs-2';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

export default function SourceIPChart({ data = [] }) {
  const labels = data.map(d => d.ip);
  const counts = data.map(d => d.count);

  const chartData = {
    labels,
    datasets: [{
      label: 'Threat Count',
      data:  counts,
      backgroundColor: counts.map((_, i) =>
        i < 3 ? 'rgba(255, 71, 87, 0.7)' : 'rgba(0, 212, 255, 0.4)'
      ),
      borderColor: counts.map((_, i) =>
        i < 3 ? '#ff4757' : '#00d4ff'
      ),
      borderWidth:  1.5,
      borderRadius: 4,
    }],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    indexAxis: 'y',
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: '#111b30',
        borderColor: 'rgba(0,212,255,0.3)',
        borderWidth: 1,
        titleColor: '#e2e8f0',
        bodyColor: '#8892a4',
        callbacks: {
          title: (items) => items[0].label,
          label:  (ctx) => ` ${ctx.parsed.x} threats`,
        }
      },
    },
    scales: {
      x: {
        grid:  { color: 'rgba(0,212,255,0.05)' },
        ticks: { color: '#8892a4', font: { size: 11 } },
        border:{ color: 'rgba(0,212,255,0.1)' },
        beginAtZero: true,
      },
      y: {
        grid:  { color: 'transparent' },
        ticks: { color: '#8892a4', font: { size: 10, family: 'JetBrains Mono' } },
        border:{ color: 'rgba(0,212,255,0.1)' },
      },
    },
  };

  if (!data.length) return <div className="empty-state">No data</div>;
  return <Bar data={chartData} options={options} />;
}
