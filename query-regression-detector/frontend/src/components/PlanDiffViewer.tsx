import React from 'react';
import { ComparisonData } from '../types';
import { ArrowRight, CheckCircle, XCircle, AlertTriangle, Cpu, HardDrive, Layers } from 'lucide-react';

interface PlanDiffViewerProps {
  comparison: ComparisonData;
}

export const PlanDiffViewer: React.FC<PlanDiffViewerProps> = ({ comparison }) => {
  const { plan_diff, baseline, after_execution } = comparison;
  const { before, after, diff, explanation, recommendations } = plan_diff;

  return (
    <div className="space-y-6">
      {/* Dynamic Summary Banner */}
      <div className="p-4 rounded-xl glass-card border border-slate-700/80 bg-gradient-to-r from-slate-900 via-slate-850 to-slate-900 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">Root Cause Explanation</span>
          <p className="text-sm font-medium text-slate-200 mt-0.5 leading-relaxed">{explanation}</p>
        </div>
        <div className="flex items-center gap-3 shrink-0">
          <div className="text-right">
            <span className="text-[10px] uppercase font-bold text-slate-400">Latency Ratio</span>
            <div className="text-xl font-extrabold text-rose-400">{diff.latency_ratio}x Baseline</div>
          </div>
        </div>
      </div>

      {/* Side by Side Plan Comparison */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* BEFORE Card */}
        <div className="glass-panel p-5 rounded-xl border border-slate-800 space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
              <h4 className="text-sm font-bold text-slate-200">BEFORE (Historical Baseline)</h4>
            </div>
            <span className="text-xs font-mono text-emerald-400 font-semibold">{before.execution_time_ms} ms</span>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            <div className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="text-slate-400 block text-[10px] uppercase">Scan Strategy</span>
              <span className="font-semibold text-slate-200 mt-0.5 block">{before.scan_type}</span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="text-slate-400 block text-[10px] uppercase">Index Used</span>
              <span className="font-semibold text-emerald-400 mt-0.5 block flex items-center gap-1">
                <CheckCircle className="w-3 h-3" /> {before.index_name || 'Active Index'}
              </span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="text-slate-400 block text-[10px] uppercase">Rows Scanned</span>
              <span className="font-semibold text-slate-200 mt-0.5 block">{before.rows_scanned.toLocaleString()}</span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="text-slate-400 block text-[10px] uppercase">Plan Hash</span>
              <span className="font-mono text-slate-400 mt-0.5 block truncate">{before.plan_hash.slice(0, 12)}...</span>
            </div>
          </div>

          <div>
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1 block">Execution Plan Node</span>
            <pre className="p-3 rounded-lg bg-slate-950 text-slate-300 text-xs border border-slate-800/80 overflow-x-auto">
{`Node Type: ${before.scan_type}
Index Name: ${before.index_name || 'N/A'}
Startup Cost: 0.42
Total Cost: 84.50`}
            </pre>
          </div>
        </div>

        {/* AFTER Card */}
        <div className="glass-panel p-5 rounded-xl border border-rose-900/40 bg-rose-950/10 space-y-4">
          <div className="flex items-center justify-between border-b border-rose-900/40 pb-3">
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500 animate-pulse"></span>
              <h4 className="text-sm font-bold text-rose-200">AFTER (Current Degradation)</h4>
            </div>
            <span className="text-xs font-mono text-rose-400 font-extrabold">{after.execution_time_ms} ms</span>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            <div className={`p-2.5 rounded-lg border ${diff.scan_changed ? 'bg-rose-950/40 border-rose-800 text-rose-200' : 'bg-slate-900/60 border-slate-800'}`}>
              <span className="text-slate-400 block text-[10px] uppercase">Scan Strategy</span>
              <span className="font-semibold mt-0.5 block">{after.scan_type}</span>
            </div>
            <div className="p-2.5 rounded-lg bg-rose-950/40 border border-rose-800">
              <span className="text-slate-400 block text-[10px] uppercase">Index Status</span>
              <span className="font-semibold text-rose-400 mt-0.5 block flex items-center gap-1">
                <XCircle className="w-3 h-3" /> {after.index_name ? `${after.index_name} (UNUSED)` : 'None'}
              </span>
            </div>
            <div className="p-2.5 rounded-lg bg-rose-950/40 border border-rose-800">
              <span className="text-slate-400 block text-[10px] uppercase">Rows Scanned</span>
              <span className="font-semibold text-rose-300 mt-0.5 block">{after.rows_scanned.toLocaleString()}</span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="text-slate-400 block text-[10px] uppercase">Plan Hash</span>
              <span className="font-mono text-slate-400 mt-0.5 block truncate">{after.plan_hash.slice(0, 12)}...</span>
            </div>
          </div>

          <div>
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1 block">Execution Plan Node</span>
            <pre className="p-3 rounded-lg bg-slate-950 text-rose-200 text-xs border border-rose-900/40 overflow-x-auto">
{`Node Type: ${after.scan_type}
Relation Name: orders
Filter: (customer_id = $1 AND status = $2)
Total Cost: 3450.00`}
            </pre>
          </div>
        </div>
      </div>

      {/* Actionable Recommendations Panel */}
      <div className="glass-panel p-5 rounded-xl border border-cyan-500/30 bg-cyan-950/10">
        <h4 className="text-xs font-bold uppercase tracking-wider text-cyan-400 mb-3 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4" /> Recommended Engineering Actions (Non-Automated Guidance)
        </h4>
        <ul className="space-y-2 text-xs">
          {recommendations.map((rec, i) => (
            <li key={i} className="flex items-start gap-2 text-slate-200 bg-slate-900/60 p-2.5 rounded-lg border border-slate-800">
              <span className="px-2 py-0.5 rounded bg-cyan-500/20 text-cyan-300 font-bold text-[10px]">{i+1}</span>
              <span>{rec}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};
