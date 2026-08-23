import React from 'react';
import { FileText, Cpu, Sparkles, Database, Check } from 'lucide-react';

export default function Hero3DVisual() {
  return (
    <div className="relative w-full max-w-lg mx-auto h-48 sm:h-56 flex items-center justify-center my-4 select-none pointer-events-none perspective-1000">
      {/* Background Soft Ambient Rose Radial Glow */}
      <div className="absolute w-72 h-44 rounded-full bg-gradient-to-tr from-[#FCE7F3] via-[#FFE4EE] to-[#FFF1F6] blur-2xl opacity-70 -z-10 animate-pulse-core" />

      {/* Central Abstract AI Intelligence Core */}
      <div className="absolute z-10 flex flex-col items-center justify-center">
        {/* Outer orbital pulse ring */}
        <div className="w-20 h-20 sm:w-24 sm:h-24 rounded-full border border-[#E11D72]/20 bg-white/40 backdrop-blur-xs flex items-center justify-center shadow-xs animate-pulse-core">
          {/* Inner core */}
          <div className="w-12 h-12 sm:w-14 sm:h-14 rounded-full bg-gradient-to-br from-[#E11D72] to-[#BE185D] text-white flex items-center justify-center shadow-md shadow-[#E11D72]/20">
            <Cpu className="w-6 h-6 stroke-[1.75]" />
          </div>
        </div>

        {/* Small floating status label */}
        <div className="mt-2 inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-white/90 border border-[#F1DDE5] text-[10px] font-mono text-[#BE185D] shadow-2xs">
          <Sparkles className="w-2.5 h-2.5 text-[#E11D72]" />
          <span>Extraction Neural Core</span>
        </div>
      </div>

      {/* Left Floating Document Sheet (Datasheet Input) */}
      <div 
        className="absolute left-4 sm:left-10 top-3 z-20 w-36 sm:w-44 bg-white/95 rounded-lg border border-[#F1DDE5] p-3 shadow-md shadow-[#BE185D]/5 transform-style-3d animate-float-slow backdrop-blur-xs"
        style={{ transformOrigin: 'center center' }}
      >
        <div className="flex items-center justify-between border-b border-[#F1DDE5] pb-1.5 mb-2">
          <div className="flex items-center gap-1.5 text-[10px] font-mono font-medium text-gray-700">
            <FileText className="w-3 h-3 text-[#E11D72]" />
            <span>HV-200.pdf</span>
          </div>
          <span className="text-[9px] px-1 bg-[#FCE7F3] text-[#BE185D] rounded font-mono font-semibold">PDF</span>
        </div>
        {/* Abstract document content lines */}
        <div className="space-y-1.5">
          <div className="h-1.5 bg-gray-200 rounded w-5/6" />
          <div className="h-1.5 bg-[#FCE7F3] rounded w-full" />
          <div className="h-1.5 bg-gray-100 rounded w-4/6" />
        </div>
      </div>

      {/* Right Floating Structured Product Card (Intelligence Output) */}
      <div 
        className="absolute right-4 sm:right-10 bottom-2 z-20 w-36 sm:w-44 bg-white/95 rounded-lg border border-[#F1DDE5] p-3 shadow-md shadow-[#BE185D]/5 transform-style-3d animate-float-reverse backdrop-blur-xs"
        style={{ transformOrigin: 'center center' }}
      >
        <div className="flex items-center justify-between border-b border-[#F1DDE5] pb-1.5 mb-2">
          <div className="flex items-center gap-1.5 text-[10px] font-mono font-medium text-gray-800">
            <Database className="w-3 h-3 text-[#16A34A]" />
            <span>Schema Data</span>
          </div>
          <span className="text-[9px] px-1 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded font-mono font-semibold flex items-center gap-0.5">
            <Check className="w-2 h-2" /> 98%
          </span>
        </div>
        {/* Structured key-value preview */}
        <div className="space-y-1 text-[10px] font-mono text-gray-600">
          <div className="flex justify-between">
            <span className="text-gray-400">Pressure:</span>
            <span className="font-semibold text-gray-900">200 bar</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Material:</span>
            <span className="font-semibold text-gray-900">SS316</span>
          </div>
        </div>
      </div>

      {/* Floating abstract data particles */}
      <div className="absolute top-8 left-1/4 w-1.5 h-1.5 rounded-full bg-[#E11D72] opacity-70 animate-particle-drift" />
      <div className="absolute bottom-8 right-1/4 w-2 h-2 rounded-full bg-[#BE185D]/60 animate-particle-drift" style={{ animationDelay: '-2s' }} />
      <div className="absolute top-12 right-1/3 w-1 h-1 rounded-full bg-[#E11D72]/80 animate-particle-drift" style={{ animationDelay: '-3.5s' }} />
    </div>
  );
}
