import React, { useState } from 'react';
import UploadBox from '../components/UploadBox';
import AnalysisProgress from '../components/AnalysisProgress';
import Hero3DVisual from '../components/Hero3DVisual';
import { productService } from '../services/productService';
import { ShieldCheck, Cpu, GitCompare } from 'lucide-react';

export default function UploadPage({ onAnalysisComplete }) {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [currentStageIndex, setCurrentStageIndex] = useState(0);
  const [currentStageInfo, setCurrentStageInfo] = useState(null);
  const [analyzingFileName, setAnalyzingFileName] = useState('');

  const handleStartAnalysis = async (fileInfo) => {
    setIsAnalyzing(true);
    setAnalyzingFileName(fileInfo.name || fileInfo.fileName);
    setCurrentStageIndex(0);

    try {
      const product = await productService.analyzeProduct(fileInfo, (stageIdx, stageInfo) => {
        setCurrentStageIndex(stageIdx);
        setCurrentStageInfo(stageInfo);
      });

      setTimeout(() => {
        setIsAnalyzing(false);
        if (onAnalysisComplete) {
          onAnalysisComplete(product);
        }
      }, 500);
    } catch (err) {
      console.error('Analysis error:', err);
      setIsAnalyzing(false);
    }
  };

  if (isAnalyzing) {
    return (
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <AnalysisProgress
          currentStageIndex={currentStageIndex}
          currentStageInfo={currentStageInfo}
          fileName={analyzingFileName}
        />
      </main>
    );
  }

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-14">
      {/* Hero Section */}
      <div className="text-center max-w-3xl mx-auto mb-6 space-y-4">
        <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-[#FFF1F6] text-[#BE185D] text-xs font-mono font-medium rounded-full border border-[#F1DDE5] shadow-2xs">
          <span>Enterprise Technical Catalog Extraction</span>
        </div>

        <h1 className="text-3xl sm:text-5xl font-bold tracking-tight text-[#111111] leading-tight">
          AI-Powered Industrial<br />Product Intelligence
        </h1>

        <p className="text-sm sm:text-base text-gray-600 max-w-2xl mx-auto leading-relaxed">
          Transform scattered product information into structured, validated, explainable, commerce-ready data.
        </p>
      </div>

      {/* 3D AI + PDF Visual Element */}
      <Hero3DVisual />

      {/* Upload Component */}
      <div className="mb-16">
        <UploadBox onStartAnalysis={handleStartAnalysis} />
      </div>

      {/* Feature Pillar Highlights */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto pt-8 border-t border-[#F1DDE5]">
        <div className="p-5 bg-white border border-[#F1DDE5] rounded-xl space-y-2 shadow-xs hover:border-[#E11D72]/40 transition-colors">
          <div className="w-8 h-8 rounded-lg bg-[#FFF1F6] text-[#E11D72] flex items-center justify-center border border-[#F1DDE5]">
            <ShieldCheck className="w-4 h-4" />
          </div>
          <h2 className="text-sm font-semibold text-[#111111]">Verifiable Lineage</h2>
          <p className="text-xs text-gray-500 leading-relaxed">
            Every extracted specification is tethered directly to the source document page and verbatim text excerpt.
          </p>
        </div>

        <div className="p-5 bg-white border border-[#F1DDE5] rounded-xl space-y-2 shadow-xs hover:border-[#E11D72]/40 transition-colors">
          <div className="w-8 h-8 rounded-lg bg-emerald-50 text-[#16A34A] flex items-center justify-center border border-emerald-200">
            <Cpu className="w-4 h-4" />
          </div>
          <h2 className="text-sm font-semibold text-[#111111]">Unit Normalization</h2>
          <p className="text-xs text-gray-500 leading-relaxed">
            Automatically parses messy engineering units (bar, psi, MPa, kW) into standardized B2B commerce schemas.
          </p>
        </div>

        <div className="p-5 bg-white border border-[#F1DDE5] rounded-xl space-y-2 shadow-xs hover:border-[#E11D72]/40 transition-colors">
          <div className="w-8 h-8 rounded-lg bg-amber-50 text-[#D97706] flex items-center justify-center border border-amber-200">
            <GitCompare className="w-4 h-4" />
          </div>
          <h2 className="text-sm font-semibold text-[#111111]">Conflict Adjudication</h2>
          <p className="text-xs text-gray-500 leading-relaxed">
            Flags discrepancies between datasheets and web catalogs, routing directly to human operators for review.
          </p>
        </div>
      </div>
    </main>
  );
}
