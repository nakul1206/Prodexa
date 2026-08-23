import React, { useState } from 'react';
import { Search, ChevronRight, FileText } from 'lucide-react';
import StatusBadge from './StatusBadge';

export default function AttributeTable({ 
  attributes = [], 
  selectedAttributeId, 
  onSelectAttribute 
}) {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');

  const filteredAttributes = attributes.filter((attr) => {
    const matchesSearch = attr.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (attr.value && attr.value.toLowerCase().includes(searchTerm.toLowerCase())) ||
      (attr.normalized_value && attr.normalized_value.toLowerCase().includes(searchTerm.toLowerCase()));
    
    if (!matchesSearch) return false;
    if (statusFilter === 'all') return true;
    return (attr.status || '').toLowerCase() === statusFilter;
  });

  const getConfidenceBarColor = (conf) => {
    if (conf >= 90) return 'bg-[#16A34A]';
    if (conf >= 70) return 'bg-[#BE185D]';
    if (conf > 0) return 'bg-[#D97706]';
    return 'bg-gray-200';
  };

  return (
    <div className="bg-white border border-[#F1DDE5] rounded-xl shadow-xs overflow-hidden">
      {/* Table Header Controls */}
      <div className="p-4 border-b border-[#F1DDE5] bg-white flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-[#111111]">
            Product Attributes
          </h2>
          <p className="text-xs text-gray-500 mt-0.5">
            Extracted specifications with confidence scoring and source verification
          </p>
        </div>

        {/* Search & Filter Toolbar */}
        <div className="flex items-center gap-2">
          {/* Search box */}
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-gray-400 absolute left-2.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Filter attributes..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="text-xs pl-8 pr-3 py-1.5 bg-[#FFF7FA] border border-[#F1DDE5] rounded-md focus:bg-white focus:outline-hidden focus:ring-1 focus:ring-[#E11D72] focus:border-[#E11D72] w-44 sm:w-52 transition-all text-[#111111]"
            />
          </div>

          {/* Status filter dropdown */}
          <div className="relative">
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              aria-label="Filter attributes by status"
              className="text-xs py-1.5 pl-2.5 pr-7 bg-[#FFF7FA] border border-[#F1DDE5] rounded-md focus:bg-white focus:outline-hidden focus:ring-1 focus:ring-[#E11D72] focus:border-[#E11D72] text-gray-700 cursor-pointer transition-all"
            >
              <option value="all">All Statuses ({attributes.length})</option>
              <option value="verified">Verified</option>
              <option value="inferred">Inferred</option>
              <option value="review">Needs Review</option>
              <option value="conflict">Conflict</option>
              <option value="missing">Missing</option>
            </select>
          </div>
        </div>
      </div>

      {/* Attributes Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm border-collapse">
          <thead>
            <tr className="border-b border-[#F1DDE5] bg-[#FFF7FA] text-xs font-semibold text-gray-700">
              <th className="py-3 px-4">Attribute</th>
              <th className="py-3 px-4">Extracted Value</th>
              <th className="py-3 px-4">Normalized</th>
              <th className="py-3 px-4">Confidence</th>
              <th className="py-3 px-4">Status</th>
              <th className="py-3 px-4">Source</th>
              <th className="py-3 px-3 text-right"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#F1DDE5]/50 font-normal text-[#111111]">
            {filteredAttributes.length === 0 ? (
              <tr>
                <td colSpan="7" className="py-8 text-center text-xs text-gray-500 bg-white">
                  No attributes found matching your criteria.
                </td>
              </tr>
            ) : (
              filteredAttributes.map((attr) => {
                const isSelected = selectedAttributeId === attr.id;
                const displayValue = attr.value 
                  ? `${attr.value}${attr.unit ? ` ${attr.unit}` : ''}`
                  : '—';
                const displayNormalized = attr.normalized_value 
                  ? `${attr.normalized_value}${attr.normalized_unit ? ` ${attr.normalized_unit}` : ''}`
                  : '—';

                return (
                  <tr
                    key={attr.id}
                    onClick={() => onSelectAttribute(attr)}
                    className={`cursor-pointer transition-all group ${
                      isSelected 
                        ? 'bg-[#FFF1F6] ring-1 ring-inset ring-[#E11D72]/40' 
                        : 'bg-white hover:bg-[#FFF7FA]'
                    }`}
                  >
                    {/* Attribute Name */}
                    <td className="py-3.5 px-4 font-medium text-[#111111]">
                      <div className="flex items-center gap-1.5">
                        <span className="group-hover:text-[#BE185D] transition-colors">{attr.name}</span>
                      </div>
                    </td>

                    {/* Extracted Value */}
                    <td className="py-3.5 px-4 font-mono text-xs text-[#111111]">
                      {displayValue}
                    </td>

                    {/* Normalized Value */}
                    <td className="py-3.5 px-4 font-mono text-xs text-gray-700">
                      {displayNormalized}
                    </td>

                    {/* Confidence */}
                    <td className="py-3.5 px-4">
                      {attr.confidence > 0 ? (
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-xs font-medium w-7 text-gray-900">
                            {attr.confidence}%
                          </span>
                          <div className="w-16 h-1.5 bg-[#FFF1F6] border border-[#F1DDE5]/60 rounded-full overflow-hidden">
                            <div
                              className={`h-full rounded-full ${getConfidenceBarColor(attr.confidence)}`}
                              style={{ width: `${attr.confidence}%` }}
                            />
                          </div>
                        </div>
                      ) : (
                        <span className="text-xs text-gray-400 font-mono">—</span>
                      )}
                    </td>

                    {/* Status Badge */}
                    <td className="py-3.5 px-4">
                      <StatusBadge status={attr.status} size="sm" />
                    </td>

                    {/* Source */}
                    <td className="py-3.5 px-4">
                      {attr.source?.file ? (
                        <span className="inline-flex items-center gap-1 text-xs text-gray-700 font-mono bg-[#FFF7FA] border border-[#F1DDE5] px-2 py-0.5 rounded">
                          <FileText className="w-3 h-3 text-[#E11D72] shrink-0" />
                          <span className="truncate max-w-[120px]">{attr.source.file}</span>
                          {attr.source.page && (
                            <span className="text-gray-500 font-sans font-semibold">· p.{attr.source.page}</span>
                          )}
                        </span>
                      ) : (
                        <span className="text-xs text-gray-400 font-mono">—</span>
                      )}
                    </td>

                    {/* Action Arrow */}
                    <td className="py-3.5 px-3 text-right">
                      <ChevronRight 
                        className={`w-4 h-4 transition-transform ${
                          isSelected 
                            ? 'text-[#BE185D] translate-x-0.5' 
                            : 'text-gray-300 group-hover:text-[#BE185D] group-hover:translate-x-0.5'
                        }`} 
                      />
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Table Footer Summary */}
      <div className="px-4 py-3 border-t border-[#F1DDE5] bg-[#FFF7FA] flex items-center justify-between text-xs text-gray-500">
        <span>Showing {filteredAttributes.length} of {attributes.length} attributes</span>
        <span className="text-gray-500 italic">Click any row to inspect source evidence</span>
      </div>
    </div>
  );
}
