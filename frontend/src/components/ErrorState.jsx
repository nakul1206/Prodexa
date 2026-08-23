import React from 'react';
import { AlertOctagon, RotateCcw } from 'lucide-react';

export default function ErrorState({ 
  title = 'Something went wrong', 
  message = "We couldn't load this product data.", 
  onRetry 
}) {
  return (
    <div className="py-16 px-4 text-center max-w-md mx-auto space-y-4">
      <div className="w-12 h-12 rounded-full bg-red-50 text-[#DC2626] flex items-center justify-center mx-auto border border-red-200">
        <AlertOctagon className="w-6 h-6" />
      </div>

      <div className="space-y-1">
        <h3 className="text-base font-semibold text-[#111111]">{title}</h3>
        <p className="text-xs sm:text-sm text-gray-500">{message}</p>
      </div>

      {onRetry && (
        <div>
          <button
            onClick={onRetry}
            className="inline-flex items-center gap-2 px-4 py-2 text-xs font-medium text-gray-700 bg-white border border-[#F1DDE5] rounded-lg hover:bg-[#FFF1F6] hover:text-[#BE185D] cursor-pointer shadow-2xs transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Try Again</span>
          </button>
        </div>
      )}
    </div>
  );
}
