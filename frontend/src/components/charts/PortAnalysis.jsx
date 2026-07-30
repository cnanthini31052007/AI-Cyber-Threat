import {
  Chart as ChartJS, RadialLinearScale,
  ArcElement, Tooltip, Legend
} from 'chart.js';
import { PolarArea } from 'react-chartjs-2';

ChartJS.register(RadialLinearScale, ArcElement, Tooltip, Legend);

const PORT_COLORS = [
  '#ff4757', '#ffa502', '#00d4ff', '#00ff88', '#a29bfe',
  '#fd79a8', '#74b9ff', '#eccc68', '#ff6b81', '#55efc4'
];

export default function PortAnalysis({ data = [] }) {
  const chartData = {
    labels: data.map(d => `${d.protocol}:${d.port}`),
    datasets: [{
      data:            data.map(d => d.count),
      backgroundColor: data.map((_, i) => PORT_COLORS[i % PORT_COLORS.length] + '66'),
      borderColor:     data.map((_, i) => PORT_COLORS[i % PORT_COLORS.length]),
      borderWidth:     1.5,
    }],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'right',
        labels: {
          color: '#8892a4',
          font: { size: 11, family: 'Inter' },
          padding: 10,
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
          label: (ctx) => ` ${ctx.parsed.r} threats on port ${data[ctx.dataIndex]?.port}`,
        }
      },
    },
    scales: {
      r: {
        grid:        { color: 'rgba(0,212,255,0.08)' },
        ticks:       { color: '#8892a4', font: { size: 10 }, backdropColor: 'transparent' },
        pointLabels: { color: '#8892a4', font: { size: 10 } },
      }
    },
  };

  if (!data.length) return <div className="empty-state">No port data</div>;
  return <PolarArea data={chartData} options={options} />;
}
