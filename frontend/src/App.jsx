import React, { useState } from 'react';
import Header from './components/Header';
import UploadPage from './pages/Upload';
import DashboardPage from './pages/Dashboard';
import ProductsPage from './pages/Products';

export default function App() {
  const [currentView, setCurrentView] = useState('upload'); // 'upload' | 'dashboard' | 'products'
  const [activeProductId, setActiveProductId] = useState('HV-200');

  const handleNavigate = (view, productId = null) => {
    setCurrentView(view);
    if (productId) {
      setActiveProductId(productId);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleAnalysisComplete = (result) => {
    if (result?.is_batch) {
      setCurrentView('products');
    } else if (result?.product_id) {
      setActiveProductId(result.product_id);
      setCurrentView('dashboard');
    } else {
      setCurrentView('products');
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen bg-[#FFF7FA] text-[#111111] flex flex-col font-sans selection:bg-[#FCE7F3] selection:text-[#BE185D]">
      {/* Top Application Navigation */}
      <Header
        currentView={currentView}
        onNavigate={handleNavigate}
        activeProductId={activeProductId}
      />

      {/* Main Content Router */}
      <div className="flex-1">
        {currentView === 'upload' && (
          <UploadPage
            onAnalysisComplete={handleAnalysisComplete}
          />
        )}

        {currentView === 'dashboard' && (
          <DashboardPage
            productId={activeProductId}
            onNavigateToProducts={() => handleNavigate('products')}
          />
        )}

        {currentView === 'products' && (
          <ProductsPage
            onSelectProduct={(productId) => handleNavigate('dashboard', productId)}
            onNavigateToUpload={() => handleNavigate('upload')}
          />
        )}
      </div>

      {/* Enterprise Minimal Footer */}
      <footer className="border-t border-[#F1DDE5] bg-[#FFF7FA] py-6 mt-16 text-xs text-gray-500">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-3 text-center sm:text-left">
          <div>
            <span className="font-bold text-[#111111]">PRODEXA</span>
            <span className="mx-2 text-gray-300">·</span>
            <span>AI-Powered Industrial Product Intelligence</span>
          </div>
          <div className="text-gray-400 font-mono text-[11px]">
            Frontend Prototype · Standalone Mock Service Layer
          </div>
        </div>
      </footer>
    </div>
  );
}
