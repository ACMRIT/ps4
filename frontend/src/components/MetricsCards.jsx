import { Activity, Clock, BarChart3, TrendingUp } from 'lucide-react';

export default function MetricsCards({ metrics }) {
  if (!metrics) return null;

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
      <div className="glass-card p-6 flex items-center gap-4">
        <div className="p-3 bg-brand-500/20 rounded-xl">
          <Activity className="w-6 h-6 text-brand-400" />
        </div>
        <div>
          <p className="text-sm text-gray-400">Total Recommendations</p>
          <p className="text-2xl font-bold">{metrics.total_recommendations}</p>
        </div>
      </div>
      
      <div className="glass-card p-6 flex items-center gap-4">
        <div className="p-3 bg-green-500/20 rounded-xl">
          <TrendingUp className="w-6 h-6 text-green-400" />
        </div>
        <div>
          <p className="text-sm text-gray-400">Avg Score</p>
          <p className="text-2xl font-bold">{metrics.avg_score?.toFixed(2)}</p>
        </div>
      </div>

      <div className="glass-card p-6 flex items-center gap-4">
        <div className="p-3 bg-blue-500/20 rounded-xl">
          <Clock className="w-6 h-6 text-blue-400" />
        </div>
        <div>
          <p className="text-sm text-gray-400">Scheduled %</p>
          <p className="text-2xl font-bold">{metrics.scheduled_percent?.toFixed(1)}%</p>
        </div>
      </div>

      <div className="glass-card p-6 flex items-center gap-4">
        <div className="p-3 bg-purple-500/20 rounded-xl">
          <BarChart3 className="w-6 h-6 text-purple-400" />
        </div>
        <div>
          <p className="text-sm text-gray-400">Top Platform</p>
          <p className="text-2xl font-bold">
            {metrics.platform_distribution?.Instagram > metrics.platform_distribution?.YouTube 
              ? 'Instagram' 
              : 'YouTube'}
          </p>
        </div>
      </div>
    </div>
  );
}
