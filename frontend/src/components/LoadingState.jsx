import React from 'react';
import { Loader2 } from 'lucide-react';

export default function LoadingState({ message = 'Loading product intelligence...' }) {
  return (
    <div className="py-20 flex flex-col items-center justify-center text-center space-y-3">
      <div className="p-3 bg-[#FFF1F6] border border-[#F1DDE5] rounded-full text-[#E11D72] shadow-2xs">
        <Loader2 className="w-6 h-6 animate-spin" />
      </div>
      <p className="text-sm font-semibold text-[#111111]">{message}</p>
      <p className="text-xs text-gray-500">Retrieving parsed schema attributes and evidence links</p>
    </div>
  );
}
