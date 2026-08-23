import React from 'react';
import { AlertTriangle, CheckCircle2 } from 'lucide-react';

export default function ReviewBanner({ reviewRequired, conflictCount = 0 }) {
  if (reviewRequired) {
    return (
      <div className="bg-amber-50/80 border border-amber-200/90 rounded-xl p-4 mb-6 flex items-start gap-3.5 text-amber-900 shadow-2xs">
        <div className="p-1 bg-amber-100/90 rounded-md text-[#D97706] mt-0.5 shrink-0">
          <AlertTriangle className="w-4 h-4" />
        </div>
        <div className="flex-1">
          <h2 className="text-sm font-semibold text-amber-950">
            Human Review Required
          </h2>
          <p className="mt-0.5 text-xs sm:text-sm text-amber-800 leading-relaxed">
            Some product information contains conflicting or uncertain values that should be verified before publishing.
            {conflictCount > 0 && ` (${conflictCount} active conflict item detected below).`}
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-emerald-50/70 border border-emerald-200/80 rounded-xl p-3.5 mb-6 flex items-center gap-3 text-emerald-900 shadow-2xs">
      <div className="p-1 bg-emerald-100 rounded-md text-[#16A34A] shrink-0">
        <CheckCircle2 className="w-4 h-4" />
      </div>
      <div className="text-xs sm:text-sm">
        <span className="font-semibold text-emerald-950">Validation Verified</span> — No unresolved source conflicts detected. All attributes conform to schema standards.
      </div>
    </div>
  );
}
