import React from 'react';
import { Check, Loader2, Sparkles, FileText } from 'lucide-react';

export default function AnalysisProgress({ currentStageIndex = 0, currentStageInfo, fileName }) {
  const stages = [
    { id: 0, label: 'Reading product document', detail: 'Parsing text and geometric vector structure' },
    { id: 1, label: 'Extracting specifications', detail: 'Locating technical tables, attributes, and units' },
    { id: 2, label: 'Validating product attributes', detail: 'Cross-checking normalized values and source evidence' },
    { id: 3, label: 'Generating product intelligence', detail: 'Synthesizing confidence matrix and conflict checks' }
  ];

  const progressPercent = Math.min(100, Math.round(((currentStageIndex + 1) / stages.length) * 100));

  return (
    <div className="min-h-[520px] flex items-center justify-center p-4">
      <div className="w-full max-w-md bg-white border border-[#F1DDE5] rounded-xl p-8 shadow-xs space-y-6">
        {/* Brand header */}
        <div className="text-center space-y-1.5">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-[#FFF1F6] border border-[#F1DDE5] rounded-full text-xs font-mono font-medium text-[#BE185D]">
            <Sparkles className="w-3.5 h-3.5 text-[#E11D72] animate-pulse" />
            <span>PRODEXA AI Engine</span>
          </div>
          <h2 className="text-xl font-semibold text-[#111111]">
            Analyzing Product
          </h2>
          <p className="text-xs text-gray-500 font-mono">
            {fileName || 'HV-200_Datasheet.pdf'}
          </p>
        </div>

        {/* Global Progress Bar */}
        <div className="space-y-1.5">
          <div className="flex justify-between text-xs text-gray-500 font-mono">
            <span>Processing Pipeline</span>
            <span className="text-[#BE185D] font-semibold">{progressPercent}%</span>
          </div>
          <div className="w-full h-1.5 bg-[#FFF1F6] rounded-full overflow-hidden border border-[#F1DDE5]/60">
            <div 
              className="h-full bg-gradient-to-r from-[#E11D72] to-[#BE185D] transition-all duration-500 ease-out"
              style={{ width: `${progressPercent}%` }}
            />
          </div>
        </div>

        {/* Pipeline Stages */}
        <div className="space-y-3 pt-2">
          {stages.map((stage, idx) => {
            const isCompleted = currentStageIndex > idx;
            const isCurrent = currentStageIndex === idx;
            const isUpcoming = currentStageIndex < idx;

            return (
              <div 
                key={stage.id}
                className={`flex items-start gap-3 p-3 rounded-lg border transition-all ${
                  isCurrent 
                    ? 'bg-[#FFF7FA] border-[#E11D72]/40 text-[#111111]' 
                    : isCompleted
                    ? 'bg-gray-50/70 border-[#F1DDE5] text-gray-700'
                    : 'bg-white border-transparent text-gray-400'
                }`}
              >
                {/* Stage status indicator */}
                <div className="mt-0.5 shrink-0">
                  {isCompleted && (
                    <div className="w-4 h-4 rounded-full bg-[#16A34A] text-white flex items-center justify-center">
                      <Check className="w-3 h-3 stroke-[3]" />
                    </div>
                  )}
                  {isCurrent && (
                    <div className="w-4 h-4 rounded-full bg-[#E11D72] text-white flex items-center justify-center">
                      <Loader2 className="w-3 h-3 animate-spin stroke-[2.5]" />
                    </div>
                  )}
                  {isUpcoming && (
                    <div className="w-4 h-4 rounded-full border border-gray-300 flex items-center justify-center">
                      <span className="text-[10px] text-gray-400">○</span>
                    </div>
                  )}
                </div>

                {/* Stage labels */}
                <div className="flex-1 text-xs">
                  <div className={`font-medium ${isCurrent ? 'text-[#BE185D] font-semibold' : ''}`}>
                    {stage.label}
                  </div>
                  {isCurrent && (
                    <div className="text-[11px] text-[#BE185D]/80 mt-0.5">
                      {stage.detail}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        {/* Bottom subtle note */}
        <div className="text-center pt-2">
          <p className="text-[11px] text-gray-400">
            Extracting deep attribute lineage & confidence scores...
          </p>
        </div>
      </div>
    </div>
  );
}
