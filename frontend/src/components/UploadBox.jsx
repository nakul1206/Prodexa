import React, { useState, useRef } from 'react';
import { Upload, FileText, X, ArrowRight, Sparkles } from 'lucide-react';
import { sampleUploadOptions } from '../data/mockProductData';

export default function UploadBox({ onStartAnalysis }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      processFile(files[0]);
    }
  };

  const handleFileInputChange = (e) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      processFile(files[0]);
    }
  };

  const processFile = (file) => {
    if (!file.name.toLowerCase().endsWith('.pdf') && file.type !== 'application/pdf') {
      alert('Please upload a PDF document.');
      return;
    }
    const fileSizeFormatted = file.size > 1024 * 1024 
      ? `${(file.size / (1024 * 1024)).toFixed(1)} MB` 
      : `${Math.round(file.size / 1024)} KB`;

    setSelectedFile({
      name: file.name,
      size: fileSizeFormatted,
      fileObject: file
    });
  };

  const handleSelectSample = (sample) => {
    setSelectedFile({
      name: sample.fileName,
      size: sample.fileSize,
      productId: sample.productId,
      title: sample.title
    });
  };

  const handleRemove = () => {
    setSelectedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleSubmit = () => {
    if (selectedFile && onStartAnalysis) {
      onStartAnalysis(selectedFile);
    }
  };

  return (
    <div className="w-full max-w-2xl mx-auto">
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileInputChange}
        accept=".pdf,application/pdf"
        className="hidden"
      />

      {!selectedFile ? (
        <div className="space-y-6">
          {/* Main Drop Zone */}
          <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-xl p-10 sm:p-14 text-center cursor-pointer transition-all bg-white shadow-xs ${
              isDragging 
                ? 'border-[#E11D72] bg-[#FFF7FA] ring-4 ring-[#FCE7F3]' 
                : 'border-[#F1DDE5] hover:border-[#E11D72]/80 hover:bg-[#FFF7FA]'
            }`}
          >
            <div className="flex flex-col items-center justify-center space-y-4">
              <div className="w-12 h-12 rounded-full bg-[#FFF1F6] border border-[#F1DDE5] flex items-center justify-center text-[#E11D72] group-hover:scale-105 transition-all">
                <Upload className="w-6 h-6 stroke-[1.75]" />
              </div>

              <div className="space-y-1">
                <h3 className="text-base font-semibold text-[#111111]">
                  Upload Product Document
                </h3>
                <p className="text-xs sm:text-sm text-gray-500">
                  Drop your PDF here or <span className="text-[#E11D72] font-medium hover:underline">browse your files</span>
                </p>
              </div>

              <span className="inline-block text-[11px] font-mono uppercase tracking-wider text-gray-500 bg-[#FFF7FA] px-2.5 py-0.5 rounded border border-[#F1DDE5]">
                PDF only
              </span>
            </div>
          </div>

          {/* Quick Preset Samples */}
          <div className="pt-2 text-center">
            <span className="text-xs text-gray-500 block mb-2.5">
              Or test with sample industrial datasheets:
            </span>
            <div className="flex flex-wrap items-center justify-center gap-2">
              {sampleUploadOptions.map((sample) => (
                <button
                  key={sample.productId}
                  type="button"
                  onClick={() => handleSelectSample(sample)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-mono bg-white hover:bg-[#FFF1F6] text-gray-800 border border-[#F1DDE5] hover:border-[#E11D72]/50 rounded-md transition-all cursor-pointer shadow-2xs"
                >
                  <FileText className="w-3.5 h-3.5 text-[#E11D72]" />
                  <span>{sample.fileName}</span>
                  <span className="text-gray-400 font-sans text-[11px]">({sample.fileSize})</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      ) : (
        /* File Selected State */
        <div className="space-y-6 animate-in fade-in duration-200">
          <div className="border border-[#F1DDE5] bg-white rounded-xl p-6 shadow-xs flex items-center justify-between gap-4">
            <div className="flex items-center gap-3.5 min-w-0">
              <div className="p-3 bg-[#FFF1F6] text-[#E11D72] rounded-lg border border-[#F1DDE5] shrink-0">
                <FileText className="w-6 h-6" />
              </div>
              <div className="min-w-0">
                <div className="font-mono text-sm font-semibold text-[#111111] truncate">
                  {selectedFile.name}
                </div>
                <div className="text-xs text-gray-500 mt-0.5">
                  {selectedFile.size} {selectedFile.title && `· ${selectedFile.title}`}
                </div>
              </div>
            </div>

            <button
              onClick={handleRemove}
              className="text-xs font-medium text-gray-500 hover:text-[#DC2626] px-3 py-1.5 rounded-md hover:bg-[#FFF1F6] transition-colors cursor-pointer"
            >
              Remove
            </button>
          </div>

          <div className="flex justify-center">
            <button
              onClick={handleSubmit}
              className="inline-flex items-center justify-center gap-2 px-8 py-3.5 text-sm font-semibold text-white bg-[#E11D72] hover:bg-[#BE185D] active:bg-[#9D174D] rounded-lg shadow-sm hover:shadow transition-all cursor-pointer w-full sm:w-auto min-w-[220px]"
            >
              <Sparkles className="w-4 h-4" />
              <span>Analyze Product</span>
              <ArrowRight className="w-4 h-4 ml-1" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
