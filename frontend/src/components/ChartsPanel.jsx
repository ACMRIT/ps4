import { Pie, Bar, Doughnut } from 'react-chartjs-2';

export default function ChartsPanel({ metrics, recommendations }) {
  if (!metrics || !recommendations) return null;

  const platformColors = {
    Instagram: '#c13584',
    YouTube: '#ff0000',
    TikTok: '#25f4ee',
    Twitter: '#1DA1F2',
    LinkedIn: '#0077b5',
    Snapchat: '#FFFC00'
  };

  const platformData = {
    labels: Object.keys(metrics.platform_distribution),
    datasets: [{
      data: Object.values(metrics.platform_distribution),
      backgroundColor: Object.keys(metrics.platform_distribution).map(p => platformColors[p] || '#9ca3af'),
      borderWidth: 0,
    }]
  };

  const scheduleData = {
    labels: ['Scheduled', 'Post Now'],
    datasets: [{
      data: [metrics.scheduled_percent, 100 - metrics.scheduled_percent],
      backgroundColor: ['#8b5cf6', '#10b981'],
      borderWidth: 0,
    }]
  };

  // Group by hour
  const hourCounts = new Array(24).fill(0);
  recommendations.forEach(r => {
    hourCounts[r.time_slot]++;
  });

  const timeSlotData = {
    labels: Array.from({length: 24}, (_, i) => `${i}:00`),
    datasets: [{
      label: 'Recommended Posts',
      data: hourCounts,
      backgroundColor: '#3b82f6',
      borderRadius: 4,
    }]
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: { position: 'bottom', labels: { color: '#9ca3af' } }
    }
  };
  
  const barOptions = {
    ...chartOptions,
    scales: {
      x: { ticks: { color: '#9ca3af' }, grid: { color: '#374151' } },
      y: { ticks: { color: '#9ca3af' }, grid: { color: '#374151' } }
    }
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
      <div className="glass-card p-6 flex flex-col items-center">
        <h3 className="text-lg font-medium text-gray-300 mb-4 w-full text-center">Platform Distribution</h3>
        <div className="w-full max-w-[250px] aspect-square flex items-center justify-center">
          <Pie data={platformData} options={chartOptions} />
        </div>
      </div>
      <div className="glass-card p-6 flex flex-col items-center">
        <h3 className="text-lg font-medium text-gray-300 mb-4 w-full text-center">Schedule vs Now</h3>
        <div className="w-full max-w-[250px] aspect-square flex items-center justify-center">
          <Doughnut data={scheduleData} options={chartOptions} />
        </div>
      </div>
      <div className="glass-card p-6 flex flex-col items-center md:col-span-3 lg:col-span-1 lg:row-span-1">
        <h3 className="text-lg font-medium text-gray-300 mb-4 w-full text-center">Recommended Times</h3>
        <div className="w-full aspect-square flex items-center justify-center">
          <Bar data={timeSlotData} options={barOptions} />
        </div>
      </div>
    </div>
  );
}
