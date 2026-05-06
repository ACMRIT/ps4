import { LayoutDashboard } from 'lucide-react';

export default function Navbar() {
  return (
    <nav className="border-b border-gray-800 bg-gray-900/50 backdrop-blur-xl sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-brand-500/20 rounded-lg">
              <LayoutDashboard className="w-6 h-6 text-brand-400" />
            </div>
            <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-gray-400">
              CreatorOptimizer
            </span>
          </div>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-400">Byte_Club</span>
          </div>
        </div>
      </div>
    </nav>
  );
}
