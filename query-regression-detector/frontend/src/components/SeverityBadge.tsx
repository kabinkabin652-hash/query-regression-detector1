import React from 'react';
import { AlertTriangle, AlertOctagon, Info, CheckCircle2 } from 'lucide-react';

interface SeverityBadgeProps {
  severity: 'NORMAL' | 'WARNING' | 'REGRESSION' | 'CRITICAL' | string;
  size?: 'sm' | 'md' | 'lg';
}

export const SeverityBadge: React.FC<SeverityBadgeProps> = ({ severity, size = 'md' }) => {
  const sizeClasses = {
    sm: 'px-2 py-0.5 text-xs font-semibold',
    md: 'px-2.5 py-1 text-xs font-bold',
    lg: 'px-3 py-1.5 text-sm font-bold',
  }[size];

  switch (severity) {
    case 'CRITICAL':
      return (
        <span className={`inline-flex items-center gap-1.5 rounded-md bg-rose-500/15 text-rose-400 border border-rose-500/30 ${sizeClasses}`}>
          <AlertOctagon className="w-3.5 h-3.5" />
          CRITICAL
        </span>
      );
    case 'REGRESSION':
      return (
        <span className={`inline-flex items-center gap-1.5 rounded-md bg-amber-500/15 text-amber-400 border border-amber-500/30 ${sizeClasses}`}>
          <AlertTriangle className="w-3.5 h-3.5" />
          REGRESSION
        </span>
      );
    case 'WARNING':
      return (
        <span className={`inline-flex items-center gap-1.5 rounded-md bg-yellow-500/15 text-yellow-300 border border-yellow-500/30 ${sizeClasses}`}>
          <Info className="w-3.5 h-3.5" />
          WARNING
        </span>
      );
    case 'NORMAL':
    default:
      return (
        <span className={`inline-flex items-center gap-1.5 rounded-md bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 ${sizeClasses}`}>
          <CheckCircle2 className="w-3.5 h-3.5" />
          NORMAL
        </span>
      );
  }
};

export const ConfidenceBadge: React.FC<{ confidence: string }> = ({ confidence }) => {
  const colors: Record<string, string> = {
    HIGH: 'bg-purple-500/15 text-purple-300 border-purple-500/30',
    MEDIUM: 'bg-blue-500/15 text-blue-300 border-blue-500/30',
    LOW: 'bg-slate-500/15 text-slate-400 border-slate-500/30',
  };

  return (
    <span className={`inline-flex items-center px-2 py-0.5 text-xs font-semibold rounded border ${colors[confidence] || colors.LOW}`}>
      {confidence} CONFIDENCE
    </span>
  );
};
