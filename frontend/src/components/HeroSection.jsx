import { Zap, Upload } from 'lucide-react';

export default function HeroSection({ onUseSample, loading }) {
  return (
    <div className="relative py-20 overflow-hidden">
      <div className="absolute inset-0 bg-brand-900/20 max-w-lg mx-auto rounded-full blur-[100px] -top-20" />
      <div className="relative max-w-3xl mx-auto text-center px-4">
        <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight mb-6">
          Maximize Your <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-400 to-brand-600">Engagement</span>
        </h1>
        <p className="text-lg text-gray-400 mb-10 max-w-2xl mx-auto">
          Our deterministic engine evaluates every platform and hour combination to find the optimal posting strategy for your content.
        </p>
        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
          <button 
            onClick={onUseSample}
            disabled={loading}
            className="btn-primary flex items-center gap-2 px-6 py-3 w-full sm:w-auto"
          >
            <Zap className="w-5 h-5" />
            {loading ? 'Loading...' : 'Try Sample Data'}
          </button>
          <a href="#upload" className="btn-secondary flex items-center gap-2 px-6 py-3 w-full sm:w-auto">
            <Upload className="w-5 h-5" />
            Upload CSVs
          </a>
        </div>
      </div>
    </div>
  );
}
