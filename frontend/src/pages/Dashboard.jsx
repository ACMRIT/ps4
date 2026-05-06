import { useState, useEffect } from 'react';
import Navbar from '../components/Navbar';
import HeroSection from '../components/HeroSection';
import ManualForm from '../components/ManualForm';
import UploadPanel from '../components/UploadPanel';
import MetricsCards from '../components/MetricsCards';
import ChartsPanel from '../components/ChartsPanel';
import ResultsTable from '../components/ResultsTable';
import { api } from '../services/api';

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleUseSample = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await api.getSample();
      setData(result);
    } catch (err) {
      setError(err.message || "Failed to load sample data.");
    } finally {
      setLoading(false);
    }
  };

  const handleManualPredict = async (payload) => {
    setLoading(true);
    setError(null);
    try {
      const result = await api.predictManual(payload);
      setData(result);
    } catch (err) {
      setError(err.message || "Prediction failed.");
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (formData) => {
    setLoading(true);
    setError(null);
    try {
      const result = await api.uploadCSV(formData);
      setData(result);
    } catch (err) {
      setError(err.message || "Upload failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 font-sans pb-20">
      <Navbar />
      
      {!data && (
        <HeroSection onUseSample={handleUseSample} loading={loading} />
      )}

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-8">
        {error && (
          <div className="bg-red-500/10 border border-red-500/50 text-red-400 p-4 rounded-xl mb-8 flex items-center">
            <span className="font-semibold mr-2">Error:</span> {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
          <ManualForm onSubmit={handleManualPredict} loading={loading} />
          <UploadPanel onUpload={handleUpload} loading={loading} />
        </div>

        {data && (
          <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold">Analysis Results</h2>
              <button 
                onClick={() => setData(null)}
                className="text-sm text-gray-400 hover:text-white transition-colors"
              >
                Clear Results
              </button>
            </div>
            
            <MetricsCards metrics={data.metrics} />
            <ChartsPanel metrics={data.metrics} recommendations={data.recommendations} />
            <ResultsTable recommendations={data.recommendations} />
          </div>
        )}
      </main>
    </div>
  );
}
