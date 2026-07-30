import {
  Chart as ChartJS, CategoryScale, LinearScale,
  PointElement, LineElement, Title, Tooltip, Legend, Filler
} from 'chart.js';
import { Line } from 'react-chartjs-2';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler);

export default function ThreatTrend({ data = [] }) {
  const labels   = data.map(d => d.date);
  const threats  = data.map(d => d.threats);
  const safe     = data.map(d => d.safe);

  const chartData = {
    labels,
    datasets: [
      {
        label:           'Threats',
        data:            threats,
        borderColor:     '#ff4757',
        backgroundColor: 'rgba(255, 71, 87, 0.08)',
        borderWidth:     2.5,
        pointRadius:     4,
        pointBackgroundColor: '#ff4757',
        pointBorderColor:    '#060a14',
        pointBorderWidth:    2,
        tension:         0.4,
        fill:            true,
      },
      {
        label:           'Safe Traffic',
        data:            safe,
        borderColor:     '#00ff88',
        backgroundColor: 'rgba(0, 255, 136, 0.06)',
        borderWidth:     2.5,
        pointRadius:     4,
        pointBackgroundColor: '#00ff88',
        pointBorderColor:    '#060a14',
        pointBorderWidth:    2,
        tension:         0.4,
        fill:            true,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: 'index', intersect: false },
    plugins: {
      legend: {
        labels: {
          color: '#8892a4',
          font: { size: 12, family: 'Inter' },
          usePointStyle: true,
          pointStyleWidth: 8,
          padding: 20,
        },
      },
      tooltip: {
        backgroundColor: '#111b30',
        borderColor: 'rgba(0,212,255,0.3)',
        borderWidth: 1,
        titleColor: '#e2e8f0',
        bodyColor: '#8892a4',
      },
    },
    scales: {
      x: {
        grid:  { color: 'rgba(0,212,255,0.05)' },
        ticks: { color: '#8892a4', font: { size: 11 } },
        border:{ color: 'rgba(0,212,255,0.1)' },
      },
      y: {
        grid:  { color: 'rgba(0,212,255,0.05)' },
        ticks: { color: '#8892a4', font: { size: 11 } },
        border:{ color: 'rgba(0,212,255,0.1)' },
        beginAtZero: true,
      },
    },
  };

  if (!data.length) return <div className="empty-state">No trend data</div>;

  return <Line data={chartData} options={options} />;
}
