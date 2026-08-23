import React, { useState } from 'react';
import { X, FileText, CheckCircle, AlertTriangle, Edit3, Quote, Info } from 'lucide-react';
import StatusBadge from './StatusBadge';

export default function EvidencePanel({
  attribute,
  onClose,
  onUpdateStatus
}) {
  if (!attribute) return null;

  const [isEditing, setIsEditing] = useState(false);
  const [editedNormalized, setEditedNormalized] = useState(attribute.normalized_value || '');

  const displayRawValue = attribute.value 
    ? `${attribute.value}${attribute.unit ? ` ${attribute.unit}` : ''}`
    : 'Not Specified / Missing';

  const displayNormalized = attribute.normalized_value
    ? `${attribute.normalized_value}${attribute.normalized_unit ? ` ${attribute.normalized_unit}` : ''}`
    : '—';

  const hasDifference = attribute.value && attribute.normalized_value && 
    (attribute.value !== attribute.normalized_value || attribute.unit !== attribute.normalized_unit);

  const handleSaveEdit = () => {
    if (onUpdateStatus) {
      onUpdateStatus(attribute.id, {
        normalized_value: editedNormalized,
        status: 'verified'
      });
    }
    setIsEditing(false);
  };

  const handleApprove = () => {
    if (onUpdateStatus) {
      onUpdateStatus(attribute.id, { status: 'verified' });
    }
  };

  const handleFlagReview = () => {
    if (onUpdateStatus) {
      onUpdateStatus(attribute.id, { status: 'review' });
    }
  };

  return (
    <>
      {/* Backdrop */}
      <div 
        onClick={onClose}
        className="fixed inset-0 bg-black/25 backdrop-blur-2xs z-40 transition-opacity"
      />

      {/* Slide-over Panel */}
      <aside 
        aria-label="Attribute Evidence Details"
        className="fixed top-0 right-0 bottom-0 w-full sm:w-[480px] bg-white border-l border-[#F1DDE5] z-50 flex flex-col shadow-2xl overflow-y-auto animate-in slide-in-from-right duration-200"
      >
        {/* Panel Header */}
        <div className="p-5 border-b border-[#F1DDE5] flex items-center justify-between sticky top-0 bg-white/95 backdrop-blur-xs z-10">
          <div>
            <span className="text-[11px] font-bold text-[#BE185D] uppercase tracking-widest block font-mono">
              Attribute Evidence
            </span>
            <h2 className="text-lg font-semibold text-[#111111] mt-0.5">
              {attribute.name}
            </h2>
          </div>
          <button
            onClick={onClose}
            aria-label="Close evidence panel"
            className="p-1.5 text-gray-400 hover:text-[#111111] hover:bg-[#FFF1F6] rounded-md transition-colors cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Panel Body */}
        <div className="p-6 space-y-6 flex-1 text-sm bg-white">
          {/* Extracted vs Normalized Comparison */}
          <div className="bg-[#FFF7FA] border border-[#F1DDE5] rounded-xl p-4 space-y-3.5 shadow-2xs">
            <div>
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider block">
                Extracted Value
              </span>
              <div className="mt-1 font-mono text-base font-semibold text-[#111111]">
                {displayRawValue}
              </div>
            </div>

            <div className="pt-3 border-t border-[#F1DDE5] flex items-center justify-between">
              <div>
                <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider block">
                  Normalized Form
                </span>
                {isEditing ? (
                  <div className="mt-1 flex items-center gap-2">
                    <input
                      type="text"
                      value={editedNormalized}
                      onChange={(e) => setEditedNormalized(e.target.value)}
                      className="px-2.5 py-1 text-sm bg-white border border-[#F1DDE5] rounded font-mono focus:ring-1 focus:ring-[#E11D72] focus:border-[#E11D72] focus:outline-hidden"
                    />
                    <button
                      onClick={handleSaveEdit}
                      className="px-2.5 py-1 text-xs font-medium bg-[#E11D72] text-white rounded hover:bg-[#BE185D] cursor-pointer"
                    >
                      Save
                    </button>
                    <button
                      onClick={() => setIsEditing(false)}
                      className="px-2 py-1 text-xs font-medium text-gray-600 hover:text-[#111111] cursor-pointer"
                    >
                      Cancel
                    </button>
                  </div>
                ) : (
                  <div className="mt-1 font-mono text-base font-semibold text-[#BE185D]">
                    {displayNormalized}
                  </div>
                )}
              </div>

              {!isEditing && (
                <button
                  onClick={() => {
                    setEditedNormalized(attribute.normalized_value || '');
                    setIsEditing(true);
                  }}
                  className="text-xs text-gray-500 hover:text-[#BE185D] inline-flex items-center gap-1 font-medium cursor-pointer"
                >
                  <Edit3 className="w-3.5 h-3.5" />
                  <span>Edit</span>
                </button>
              )}
            </div>

            {hasDifference && (
              <div className="text-[11px] text-gray-600 bg-white border border-[#F1DDE5] p-2.5 rounded-lg">
                <span className="font-semibold text-gray-800">Normalization logic:</span> Standardized to industry standard unit metrics for catalog compatibility.
              </div>
            )}
          </div>

          {/* Confidence & Status Grid */}
          <div className="grid grid-cols-2 gap-3">
            {/* Confidence Box */}
            <div className="border border-[#F1DDE5] rounded-xl p-4 bg-white shadow-2xs">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider block">
                Confidence
              </span>
              <div className="mt-2 flex items-baseline gap-2">
                <span className="text-2xl font-semibold font-mono text-[#111111]">
                  {attribute.confidence}%
                </span>
              </div>
              <div className="w-full h-1.5 bg-[#FFF1F6] border border-[#F1DDE5]/60 rounded-full mt-2 overflow-hidden">
                <div 
                  className={`h-full rounded-full ${
                    attribute.confidence >= 90 ? 'bg-[#16A34A]' :
                    attribute.confidence >= 70 ? 'bg-[#BE185D]' :
                    attribute.confidence > 0 ? 'bg-[#D97706]' : 'bg-gray-200'
                  }`}
                  style={{ width: `${attribute.confidence}%` }}
                />
              </div>
            </div>

            {/* Status Box */}
            <div className="border border-[#F1DDE5] rounded-xl p-4 bg-white flex flex-col justify-between shadow-2xs">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider block">
                Status
              </span>
              <div className="mt-2">
                <StatusBadge status={attribute.status} />
              </div>
            </div>
          </div>

          {/* Source Information */}
          <div className="border border-[#F1DDE5] rounded-xl p-4 bg-white space-y-2.5 shadow-2xs">
            <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider block">
              Source Document
            </span>

            {attribute.source?.file ? (
              <div className="flex items-start gap-3 pt-1">
                <div className="p-2 bg-[#FFF1F6] rounded-lg border border-[#F1DDE5] text-[#E11D72]">
                  <FileText className="w-5 h-5" />
                </div>
                <div className="space-y-0.5">
                  <div className="font-mono text-xs font-semibold text-[#111111]">
                    {attribute.source.file}
                  </div>
                  <div className="text-xs text-gray-500">
                    Page Location: <span className="font-semibold text-gray-800">Page {attribute.source.page}</span>
                  </div>
                </div>
              </div>
            ) : (
              <p className="text-xs text-gray-400 italic pt-1">
                No direct document source detected for this attribute.
              </p>
            )}
          </div>

          {/* Original Document Evidence Excerpt */}
          <div className="border border-[#F1DDE5] rounded-xl p-4 bg-white space-y-2.5 shadow-2xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider block">
                Extracted Evidence Excerpt
              </span>
              <Quote className="w-4 h-4 text-[#BE185D]/40" />
            </div>

            {attribute.evidence ? (
              <blockquote className="bg-[#FFF7FA] border-l-2 border-[#E11D72] p-3 rounded-r-lg text-xs sm:text-sm text-gray-900 font-mono italic leading-relaxed">
                "{attribute.evidence}"
              </blockquote>
            ) : (
              <div className="p-3 bg-[#FFF7FA] text-xs text-gray-400 italic rounded-lg">
                No verbatim text snippet found in document metadata.
              </div>
            )}
          </div>

          {/* Explainability Breakdown */}
          <div className="p-3.5 bg-[#FFF1F6] border border-[#F1DDE5] rounded-xl text-xs text-gray-800 flex items-start gap-2.5 shadow-2xs">
            <Info className="w-4 h-4 text-[#E11D72] shrink-0 mt-0.5" />
            <div className="space-y-1">
              <span className="font-semibold text-[#BE185D]">Explainability Trace</span>
              <p className="text-gray-700 leading-relaxed">
                {attribute.status === 'verified' && 'Direct verbatim match located on page ' + (attribute.source?.page || 'N/A') + ' with high semantic certainty.'}
                {attribute.status === 'inferred' && 'Inferred through contextual dimensional tables with 63% model confidence.'}
                {attribute.status === 'missing' && 'Value absent in primary PDF structure. Flagged as missing schema property.'}
                {attribute.status === 'review' && 'Flagged for human operator confirmation prior to commerce catalog syndication.'}
                {attribute.status === 'conflict' && 'Conflicting source values detected across multiple product document sections.'}
              </p>
            </div>
          </div>
        </div>

        {/* Panel Footer Actions */}
        <div className="p-5 border-t border-[#F1DDE5] bg-[#FFF7FA] flex items-center gap-3">
          {attribute.status !== 'verified' && (
            <button
              onClick={handleApprove}
              className="flex-1 inline-flex items-center justify-center gap-1.5 px-3 py-2 text-xs font-medium text-white bg-[#16A34A] hover:bg-[#15803D] rounded-lg transition-colors cursor-pointer shadow-2xs"
            >
              <CheckCircle className="w-3.5 h-3.5" />
              <span>Verify Attribute</span>
            </button>
          )}

          {attribute.status !== 'review' && (
            <button
              onClick={handleFlagReview}
              className="flex-1 inline-flex items-center justify-center gap-1.5 px-3 py-2 text-xs font-medium text-amber-900 bg-amber-100 hover:bg-amber-200 border border-amber-200 rounded-lg transition-colors cursor-pointer"
            >
              <AlertTriangle className="w-3.5 h-3.5" />
              <span>Flag for Review</span>
            </button>
          )}
        </div>
      </aside>
    </>
  );
}
