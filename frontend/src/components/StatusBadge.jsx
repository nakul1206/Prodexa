import React from 'react';
import { ShieldCheck, Sparkles, AlertTriangle, AlertCircle, HelpCircle } from 'lucide-react';

export default function StatusBadge({ status, size = 'md' }) {
  const normalizedStatus = (status || 'missing').toLowerCase();

  const configs = {
    verified: {
      label: 'Verified',
      icon: ShieldCheck,
      classes: 'bg-emerald-50 text-emerald-800 border-emerald-200',
      prefix: '✓'
    },
    inferred: {
      label: 'AI Inferred',
      icon: Sparkles,
      classes: 'bg-[#FFF1F6] text-[#BE185D] border-[#F1DDE5]',
      prefix: '◇'
    },
    review: {
      label: 'Needs Review',
      icon: AlertTriangle,
      classes: 'bg-amber-50 text-amber-800 border-amber-200',
      prefix: '⚠'
    },
    conflict: {
      label: 'Conflict',
      icon: AlertCircle,
      classes: 'bg-red-50 text-red-700 border-red-200',
      prefix: '⚠'
    },
    missing: {
      label: 'Missing',
      icon: HelpCircle,
      classes: 'bg-gray-100 text-gray-500 border-gray-200',
      prefix: '—'
    }
  };

  const config = configs[normalizedStatus] || configs.missing;

  const sizeClasses = size === 'sm' 
    ? 'text-xs px-2 py-0.5' 
    : 'text-xs px-2.5 py-1';

  return (
    <span
      className={`inline-flex items-center gap-1.5 font-medium rounded-md border ${config.classes} ${sizeClasses} whitespace-nowrap shadow-2xs`}
    >
      <span className="font-mono text-xs opacity-90">{config.prefix}</span>
      <span>{config.label}</span>
    </span>
  );
}
