import React from 'react';

export default function ScoreCard({ title, value, subtitle, icon: Icon, highlight, badge }) {
  const getHighlightColor = () => {
    if (highlight === 'green') return 'text-[#16A34A]';
    if (highlight === 'amber') return 'text-[#D97706]';
    if (highlight === 'blue' || highlight === 'rose') return 'text-[#BE185D]';
    if (highlight === 'red') return 'text-[#DC2626]';
    return 'text-[#111111]';
  };

  return (
    <div className="bg-white border border-[#F1DDE5] rounded-xl p-5 flex flex-col justify-between shadow-xs hover:border-[#E11D72]/40 hover:shadow-sm transition-all">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
          {title}
        </span>
        {Icon && <Icon className="w-4 h-4 text-[#BE185D]/60" />}
      </div>

      <div className="mt-3 flex items-baseline gap-2">
        <span className={`text-3xl font-semibold tracking-tight ${getHighlightColor()}`}>
          {value}
        </span>
        {badge && (
          <span className="text-xs px-2 py-0.5 rounded font-medium bg-[#FFF1F6] text-[#BE185D] border border-[#F1DDE5]">
            {badge}
          </span>
        )}
      </div>

      {subtitle && (
        <p className="mt-2 text-xs text-gray-500 font-normal">
          {subtitle}
        </p>
      )}
    </div>
  );
}
