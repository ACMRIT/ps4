import { useState } from 'react';
import { FileUp } from 'lucide-react';

export default function UploadPanel({ onUpload, loading }) {
  const [files, setFiles] = useState({
    content: null,
    creators: null,
    historical: null,
    platform: null
  });

  const handleFileChange = (e, type) => {
    setFiles({ ...files, [type]: e.target.files[0] });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!files.content || !files.creators || !files.historical || !files.platform) {
      alert("Please upload all 4 CSV files.");
      return;
    }
    const formData = new FormData();
    formData.append('content_file', files.content);
    formData.append('creators_file', files.creators);
    formData.append('historical_engagement_file', files.historical);
    formData.append('platform_activity_file', files.platform);
    
    onUpload(formData);
  };

  return (
    <div id="upload" className="glass-card p-6">
      <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
        <FileUp className="w-5 h-5 text-brand-400" />
        Bulk CSV Upload
      </h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        {[
          { id: 'content', label: 'content.csv' },
          { id: 'creators', label: 'creators.csv' },
          { id: 'historical', label: 'historical_engagement.csv' },
          { id: 'platform', label: 'platform_activity.csv' }
        ].map(f => (
          <div key={f.id} className="flex flex-col">
            <label className="text-sm font-medium text-gray-400 mb-1">{f.label}</label>
            <input 
              type="file" 
              accept=".csv"
              onChange={(e) => handleFileChange(e, f.id)}
              className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-brand-500/10 file:text-brand-400 hover:file:bg-brand-500/20"
            />
          </div>
        ))}
        <button type="submit" disabled={loading} className="btn-secondary w-full mt-4">
          {loading ? 'Uploading & Processing...' : 'Generate Bulk Recommendations'}
        </button>
      </form>
    </div>
  );
}
