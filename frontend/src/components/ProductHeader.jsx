import React, { useState } from 'react';
import { ArrowLeft, Download, Check, Sparkles, FileText } from 'lucide-react';
import { productService } from '../services/productService';

export default function ProductHeader({ product, onBackToProducts }) {
  const [isExporting, setIsExporting] = useState(false);
  const [exported, setExported] = useState(false);

  const handleExport = async () => {
    try {
      setIsExporting(true);
      await productService.exportProduct(product.product_id);
      setExported(true);
      setTimeout(() => setExported(false), 2500);
    } catch (err) {
      console.error('Export failed:', err);
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div className="border-b border-[#F1DDE5] pb-6 mb-6">
      {/* Back button */}
      <button
        onClick={onBackToProducts}
        className="inline-flex items-center gap-1.5 text-xs font-medium text-gray-500 hover:text-[#BE185D] mb-4 transition-colors group cursor-pointer"
      >
        <ArrowLeft className="w-3.5 h-3.5 group-hover:-translate-x-0.5 transition-transform" />
        <span>Products</span>
      </button>

      {/* Main product title and actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl sm:text-3xl font-semibold text-[#111111] tracking-tight">
              {product.product_name}
            </h1>
            <span className="text-xs px-2.5 py-0.5 rounded font-mono font-medium bg-white text-[#BE185D] border border-[#F1DDE5] shadow-2xs">
              {product.product_id}
            </span>
          </div>
          
          <div className="flex flex-wrap items-center gap-2 mt-1.5 text-sm text-gray-600">
            <span className="font-medium text-gray-800">{product.manufacturer}</span>
            <span className="text-gray-300">·</span>
            <span>{product.category}</span>
            {product.file_name && (
              <>
                <span className="text-gray-300">·</span>
                <span className="inline-flex items-center gap-1 text-xs text-gray-600 font-mono bg-white px-2 py-0.5 rounded border border-[#F1DDE5]">
                  <FileText className="w-3 h-3 text-[#E11D72]" />
                  {product.file_name}
                </span>
              </>
            )}
          </div>
        </div>

        {/* Action buttons */}
        <div className="flex items-center gap-3">
          <button
            onClick={handleExport}
            disabled={isExporting}
            className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-[#F1DDE5] rounded-lg hover:bg-[#FFF1F6] hover:text-[#BE185D] hover:border-[#E11D72]/40 active:bg-[#FCE7F3] transition-all shadow-2xs cursor-pointer disabled:opacity-50"
          >
            {exported ? (
              <>
                <Check className="w-4 h-4 text-[#16A34A]" />
                <span className="text-[#16A34A]">JSON Exported</span>
              </>
            ) : (
              <>
                <Download className="w-4 h-4 text-gray-500" />
                <span>{isExporting ? 'Exporting...' : 'Export Product'}</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
