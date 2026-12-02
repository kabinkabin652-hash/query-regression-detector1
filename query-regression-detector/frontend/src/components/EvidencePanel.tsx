import React from 'react';
import { Evidence } from '../types';
import { ShieldAlert, Database, Clock, Calendar, BarChart2, GitCommit } from 'lucide-react';

interface EvidencePanelProps {
  evidences: Evidence[];
  likelyCause: string;
}

export const EvidencePanel: React.FC<EvidencePanelProps> = ({ evidences, likelyCause }) => {
  const getCategoryIcon = (cat: string) => {
    switch (cat.toUpperCase()) {
      case 'LATENCY': return <Clock className="w-4 h-4 text-amber-400" />;
      case 'PLAN_CHANGE': return <BarChart2 className="w-4 h-4 text-rose-400" />;
      case 'INDEX': return <Database className="w-4 h-4 text-cyan-400" />;
      case 'STATISTICS': return <Calendar className="w-4 h-4 text-purple-400" />;
      case 'RELEASE': return <GitCommit className="w-4 h-4 text-blue-400" />;
      default: return <ShieldAlert className="w-4 h-4 text-slate-400" />;
    }
  };

  return (
    <div className="glass-panel p-5 rounded-xl border border-slate-800 space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-100 flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 text-rose-400" />
          Regression Rationale & Evidence Audit
        </h3>
        <p className="text-xs text-slate-400 mt-1">Every HIGH/CRITICAL alert must provide transparent empirical evidence.</p>
      </div>

      {/* Likely Cause Block */}
      <div className="p-3.5 rounded-lg bg-rose-950/20 border border-rose-900/40 text-xs">
        <span className="font-bold text-rose-400 uppercase tracking-wider block text-[10px]">Probable Cause Hypothesis</span>
        <p className="text-slate-200 mt-1 font-medium">{likelyCause}</p>
      </div>

      {/* Itemized Evidence List */}
      <div className="space-y-2.5">
        <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider block">Observed Evidence Chain</span>
        {evidences.length === 0 ? (
          <p className="text-xs text-slate-500 italic">No itemized evidence generated.</p>
        ) : (
          evidences.map((ev, index) => (
            <div key={ev.id || index} className="flex items-start gap-3 p-3 rounded-lg bg-slate-900/80 border border-slate-800/80 text-xs">
              <div className="p-1.5 rounded-md bg-slate-800 shrink-0">
                {getCategoryIcon(ev.category)}
              </div>
              <div>
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">{ev.category}</span>
                <p className="text-slate-200 mt-0.5 font-medium">{ev.description}</p>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
