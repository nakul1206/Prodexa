import React from 'react';
import { Layers, Upload, Database, LayoutDashboard, RotateCcw } from 'lucide-react';
import { productService } from '../services/productService';

export default function Header({ currentView, onNavigate, activeProductId }) {
  const handleReset = () => {
    if (window.confirm('Reset local demo dataset to original default state?')) {
      productService.resetData();
      window.location.reload();
    }
  };

  return (
    <header className="border-b border-[#F1DDE5] bg-white/90 backdrop-blur-md sticky top-0 z-30 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Product Name */}
          <div className="flex items-center gap-6">
            <button 
              onClick={() => onNavigate('upload')}
              className="flex items-center gap-2.5 text-left group cursor-pointer"
            >
              <div className="w-7 h-7 rounded-md bg-[#111111] group-hover:bg-[#E11D72] text-white flex items-center justify-center font-bold text-xs tracking-tighter transition-colors shadow-2xs">
                PX
              </div>
              <div>
                <span className="font-bold text-lg tracking-tight text-[#111111] group-hover:text-[#E11D72] transition-colors">
                  PRODEXA
                </span>
              </div>
            </button>

            <span className="hidden md:inline-block text-xs font-mono text-gray-500 bg-[#FFF7FA] border border-[#F1DDE5] px-2.5 py-0.5 rounded-full">
              AI Industrial Intelligence
            </span>
          </div>

          {/* Navigation Items */}
          <div className="flex items-center gap-1 sm:gap-2">
            <button
              onClick={() => onNavigate('products')}
              className={`px-3 py-1.5 rounded-md text-xs sm:text-sm font-medium transition-all cursor-pointer inline-flex items-center gap-1.5 ${
                currentView === 'products'
                  ? 'bg-[#FCE7F3] text-[#BE185D] font-semibold border border-[#F1DDE5]'
                  : 'text-gray-600 hover:text-[#111111] hover:bg-[#FFF1F6]'
              }`}
            >
              <Database className="w-3.5 h-3.5" />
              <span>Products</span>
            </button>

            {activeProductId && (
              <button
                onClick={() => onNavigate('dashboard', activeProductId)}
                className={`px-3 py-1.5 rounded-md text-xs sm:text-sm font-medium transition-all cursor-pointer inline-flex items-center gap-1.5 ${
                  currentView === 'dashboard'
                    ? 'bg-[#FCE7F3] text-[#BE185D] font-semibold border border-[#F1DDE5]'
                    : 'text-gray-600 hover:text-[#111111] hover:bg-[#FFF1F6]'
                }`}
              >
                <LayoutDashboard className="w-3.5 h-3.5" />
                <span>Dashboard</span>
              </button>
            )}

            <button
              onClick={() => onNavigate('upload')}
              className={`px-3 py-1.5 rounded-md text-xs sm:text-sm font-medium transition-all cursor-pointer inline-flex items-center gap-1.5 ${
                currentView === 'upload'
                  ? 'bg-[#E11D72] text-white font-semibold shadow-2xs hover:bg-[#BE185D]'
                  : 'text-gray-600 hover:text-[#111111] hover:bg-[#FFF1F6]'
              }`}
            >
              <Upload className="w-3.5 h-3.5" />
              <span>Upload</span>
            </button>

            {/* Reset mock data button */}
            <button
              onClick={handleReset}
              title="Reset mock session data"
              className="p-1.5 text-gray-400 hover:text-[#BE185D] hover:bg-[#FFF1F6] rounded-md transition-colors ml-1 cursor-pointer"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
