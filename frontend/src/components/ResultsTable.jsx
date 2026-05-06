export default function ResultsTable({ recommendations }) {
  if (!recommendations || recommendations.length === 0) return null;

  return (
    <div className="glass-card overflow-hidden">
      <div className="p-6 border-b border-gray-800">
        <h2 className="text-xl font-bold">Recommendation Results</h2>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-gray-900/80 text-gray-400 text-sm">
              <th className="p-4 font-medium">Content ID</th>
              <th className="p-4 font-medium">Platform</th>
              <th className="p-4 font-medium">Time Slot</th>
              <th className="p-4 font-medium">Decision</th>
              <th className="p-4 font-medium">Score</th>
              <th className="p-4 font-medium">Confidence</th>
              <th className="p-4 font-medium">Reasons</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800 text-sm">
            {recommendations.map((rec, i) => (
              <tr key={i} className="hover:bg-gray-800/30 transition-colors">
                <td className="p-4">{rec.content_id}</td>
                <td className="p-4">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                    rec.platform === 'Instagram' ? 'bg-pink-500/20 text-pink-400' :
                    rec.platform === 'YouTube' ? 'bg-red-500/20 text-red-400' :
                    rec.platform === 'TikTok' ? 'bg-slate-500/20 text-slate-400' :
                    'bg-gray-500/20 text-gray-400'
                  }`}>
                    {rec.platform}
                  </span>
                </td>
                <td className="p-4">{rec.time_slot}:00</td>
                <td className="p-4">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${rec.decision === 'SCHEDULE' ? 'bg-purple-500/20 text-purple-400' : 'bg-green-500/20 text-green-400'}`}>
                    {rec.decision}
                  </span>
                </td>
                <td className="p-4">{rec.score?.toFixed(2)}</td>
                <td className="p-4">
                  <div className="flex items-center gap-2">
                    <div className="w-16 h-2 bg-gray-800 rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-brand-500" 
                        style={{ width: `${rec.confidence}%` }}
                      />
                    </div>
                    <span>{rec.confidence}%</span>
                  </div>
                </td>
                <td className="p-4">
                  <div className="flex flex-wrap gap-1">
                    {rec.reason?.map((r, ri) => (
                      <span key={ri} className="px-2 py-0.5 bg-gray-800 text-gray-300 rounded text-[10px]">
                        {r}
                      </span>
                    ))}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
