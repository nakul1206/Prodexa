import React, { useState } from 'react';
import { AlertCircle, CheckCircle, ShieldCheck } from 'lucide-react';

export default function ConflictAlert({ 
  conflicts = [], 
  onResolveConflict 
}) {
  if (!conflicts || conflicts.length === 0) {
    return (
      <div className="bg-white border border-[#F1DDE5] rounded-xl p-5 mt-8 shadow-xs">
        <div className="flex items-center gap-2.5">
          <div className="p-1.5 bg-emerald-100 text-[#16A34A] rounded-lg">
            <ShieldCheck className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-[#111111]">Validation & Conflicts</h3>
            <p className="text-xs text-gray-500 mt-0.5">
              Cross-source verification checks and multi-document consistency
            </p>
          </div>
        </div>

        <div className="mt-4 p-3.5 bg-emerald-50/70 border border-emerald-200/80 rounded-lg flex items-center gap-2 text-xs text-emerald-900">
          <CheckCircle className="w-4 h-4 text-[#16A34A] shrink-0" />
          <span>✓ No source conflicts detected across ingested technical catalogs and datasheets.</span>
        </div>
      </div>
    );
  }

  const activeConflicts = conflicts.filter(c => c.status === 'review' || c.status === 'unresolved');

  return (
    <div className="bg-white border border-[#F1DDE5] rounded-xl p-5 mt-8 shadow-xs">
      {/* Section Header */}
      <div className="flex items-center justify-between border-b border-[#F1DDE5] pb-4 mb-4">
        <div>
          <h3 className="text-base font-semibold text-[#111111]">
            Validation & Conflicts
          </h3>
          <p className="text-xs text-gray-500 mt-0.5">
            Cross-reference discrepancies requiring operator adjudication
          </p>
        </div>
        <span className="text-xs font-mono font-medium px-2.5 py-0.5 rounded-full bg-[#FFF1F6] text-[#BE185D] border border-[#F1DDE5]">
          {activeConflicts.length} Active
        </span>
      </div>

      {/* Conflict Cards */}
      <div className="space-y-4">
        {conflicts.map((conflict) => {
          const isResolved = conflict.status === 'resolved';
          const values = conflict.conflicting_values || conflict.values || [];

          return (
            <div 
              key={conflict.id}
              className={`border rounded-xl p-4 transition-all ${
                isResolved 
                  ? 'bg-gray-50/50 border-[#F1DDE5] opacity-80' 
                  : 'bg-white border-amber-200/90 shadow-2xs'
              }`}
            >
              {/* Conflict Header */}
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono font-bold text-[#D97706] uppercase tracking-wider flex items-center gap-1">
                    <AlertCircle className="w-3.5 h-3.5 text-[#D97706]" />
                    Source Conflict
                  </span>
                  <span className="text-gray-300">·</span>
                  <span className="font-semibold text-sm text-[#111111]">
                    {conflict.attribute_name}
                  </span>
                </div>

                <span className={`text-xs font-medium px-2 py-0.5 rounded-md border ${
                  isResolved 
                    ? 'bg-emerald-50 text-emerald-800 border-emerald-200' 
                    : 'bg-amber-50 text-amber-900 border-amber-200'
                }`}>
                  {isResolved ? '✓ Resolved' : '⚠ Needs Human Review'}
                </span>
              </div>

              {/* Source Discrepancy Comparison Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-4">
                {values.map((v, idx) => {
                  const sourceName = typeof v.source === 'object' && v.source !== null 
                    ? (v.source.file || 'Document Source')
                    : (v.source || 'Document Source');
                  const pageNum = typeof v.source === 'object' && v.source !== null 
                    ? v.source.page 
                    : v.page;
                  const isSelectedResolution = isResolved && (
                    (conflict.chosen_source && (conflict.chosen_source === sourceName || conflict.chosen_source?.file === sourceName)) ||
                    (conflict.resolved_value === v.value)
                  );

                  return (
                    <div 
                      key={idx}
                      className={`p-3.5 rounded-lg border flex flex-col justify-between ${
                        isSelectedResolution 
                          ? 'bg-emerald-50/70 border-emerald-300 ring-1 ring-emerald-500' 
                          : 'bg-[#FFF7FA] border-[#F1DDE5]'
                      }`}
                    >
                      <div>
                        <span className="text-[11px] font-semibold text-gray-500 uppercase tracking-wider block">
                          {sourceName}
                        </span>
                        <div className="font-mono text-base font-bold text-[#111111] mt-1">
                          {v.value}
                        </div>
                        {pageNum && (
                          <span className="text-xs text-gray-500 mt-1 block">
                            Document Page: <span className="font-semibold text-gray-800">p.{pageNum}</span>
                          </span>
                        )}
                      </div>

                      {!isResolved && (
                        <div className="mt-3 pt-2 border-t border-[#F1DDE5]">
                          <button
                            onClick={() => onResolveConflict && onResolveConflict(conflict.id, {
                              resolved_value: v.value,
                              chosen_source: typeof v.source === 'object' && v.source !== null ? v.source : { file: String(v.source || ''), page: pageNum || null },
                              status: 'resolved'
                            })}
                            className="w-full text-xs font-medium py-1.5 px-2.5 bg-white hover:bg-[#FFF1F6] hover:text-[#BE185D] hover:border-[#E11D72]/40 border border-[#F1DDE5] rounded-md text-gray-800 transition-all cursor-pointer shadow-2xs"
                          >
                            Accept {v.value}
                          </button>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>

              {isResolved && (
                <div className="text-xs text-emerald-900 bg-emerald-50 p-2.5 rounded-lg flex items-center gap-1.5 font-medium border border-emerald-200/60">
                  <CheckCircle className="w-3.5 h-3.5 text-[#16A34A]" />
                  <span>Adjudicated: Conflict resolved for {conflict.attribute_name}.</span>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
