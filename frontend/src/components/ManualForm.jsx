import { useState } from 'react';
import { Send } from 'lucide-react';

export default function ManualForm({ onSubmit, loading }) {
  const [formData, setFormData] = useState({
    creator_id: 1,
    content_type: 'SHORT',
    created_timestamp: 12,
    time_sensitivity: 'Medium'
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <div className="glass-card p-6">
      <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
        Manual Prediction
      </h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1">Creator ID</label>
          <input 
            type="number" 
            className="input-field" 
            value={formData.creator_id}
            onChange={e => setFormData({...formData, creator_id: parseInt(e.target.value)})}
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1">Content Type</label>
          <select 
            className="input-field"
            value={formData.content_type}
            onChange={e => setFormData({...formData, content_type: e.target.value})}
          >
            <option value="SHORT">SHORT</option>
            <option value="LONG">LONG</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1">Current Hour (0-23)</label>
          <input 
            type="number" 
            min="0" max="23"
            className="input-field" 
            value={formData.created_timestamp}
            onChange={e => setFormData({...formData, created_timestamp: parseInt(e.target.value)})}
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1">Time Sensitivity</label>
          <select 
            className="input-field"
            value={formData.time_sensitivity}
            onChange={e => setFormData({...formData, time_sensitivity: e.target.value})}
          >
            <option value="Low">Low</option>
            <option value="Medium">Medium</option>
            <option value="High">High</option>
          </select>
        </div>
        <button type="submit" disabled={loading} className="btn-primary w-full flex justify-center items-center gap-2">
          {loading ? 'Processing...' : 'Get Recommendation'}
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
}
