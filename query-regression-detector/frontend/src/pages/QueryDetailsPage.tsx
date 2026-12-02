import React, { useEffect, useState } from 'react';
import { ComparisonData, QueryItem } from '../types';
import { api } from '../services/api';
import { SeverityBadge, ConfidenceBadge } from '../components/SeverityBadge';
import { PlanDiffViewer } from '../components/PlanDiffViewer';
import { EvidencePanel } from '../components/EvidencePanel';
import { ArrowLeft, Clock, Database, GitCommit, Layers, AlertOctagon, CheckCircle2 } from 'lucide-react';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';

interface QueryDetailsPageProps {
  queryId: string;
  userEmail: string;
  onBack: () => void;
}

export const QueryDetailsPage: React.FC<QueryDetailsPageProps> = ({ queryId, userEmail, onBack }) => {
  const [comparison, setComparison] = useState<ComparisonData | null>(null);
  const [queryInfo, setQueryInfo] = useState<QueryItem | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      setError(null);
      try {
        const [compData, qData] = await Promise.all([
          api.getQueryComparison(userEmail, queryId),
          api.getQuery(userEmail, queryId)
        ]);
        setComparison(compData);
        setQueryInfo(qData);
      } catch (err: any) {
        setError(err.message || 'Failed to load query details');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [queryId, userEmail]);

  if (loading) {
    return (
      <div className="p-12 text-center text-slate-400">
        <div className="w-8 h-8 border-2 border-cyan-400 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
        Loading execution plan comparison & evidence telemetry for {queryId}...
      </div>
    );
  }

  if (error || !comparison) {
    return (
      <div className="p-8 text-center text-rose-400 bg-rose-950/20 border border-rose-900/40 rounded-xl">
        <p className="font-bold">Error loading query telemetry:</p>
        <p className="text-xs text-slate-300 mt-1">{error}</p>
        <button onClick={onBack} className="mt-4 px-4 py-1.5 rounded bg-slate-800 text-slate-200 text-xs font-semibold">
          Return to Dashboard
        </button>
      </div>
    );
  }

  const { regression, baseline, plan_diff, after_execution } = comparison;

  // Timeline chart data for QRY_042
  const timelineData = [
    { label: 'T-10 (Baseline)', time: 81.2, p95: 118.0, rows: 12400 },
    { label: 'T-8', time: 82.5, p95: 120.5, rows: 12400 },
    { label: 'T-5 (REL_017)', time: 82.0, p95: 119.0, rows: 12400 },
    { label: 'T-2', time: 83.1, p95: 121.0, rows: 12400 },
    { label: 'T-0 (REL_018)', time: 345.0, p95: 612.0, rows: 184000 },
    { label: 'Current', time: 342.0, p95: 608.0, rows: 184000 },
  ];

  return (
    <div className="space-y-6">
      {/* Top Navigation Bar */}
      <div className="flex items-center justify-between">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 text-xs font-semibold border border-slate-800 transition-all"
        >
          <ArrowLeft className="w-3.5 h-3.5" /> Back to Dashboard
        </button>
        <div className="flex items-center gap-2">
          {regression && <SeverityBadge severity={regression.severity} size="lg" />}
          {regression && <ConfidenceBadge confidence={regression.confidence} />}
        </div>
      </div>

      {/* Query Header Metadata Panel */}
      <div className="glass-panel p-5 rounded-xl border border-slate-800 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex items-center gap-3">
              <h2 className="text-xl font-bold font-mono text-cyan-400">{queryId}</h2>
              <span className="px-2.5 py-0.5 rounded bg-slate-800 text-slate-300 text-xs font-semibold">
                {queryInfo?.organisation_id} ({queryInfo?.schema_id})
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-1 font-mono break-all">{queryInfo?.normalized_query_text}</p>
          </div>

          <div className="flex items-center gap-3 text-xs shrink-0">
            <div className="p-2.5 rounded-lg bg-slate-900 border border-slate-800">
              <span className="text-slate-500 block text-[10px] uppercase">Correlated Release</span>
              <span className="font-mono text-blue-400 font-bold mt-0.5 block">{after_execution?.release_id || 'REL_018'}</span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900 border border-slate-800">
              <span className="text-slate-500 block text-[10px] uppercase">Pre-Impact Status</span>
              <span className="font-bold text-emerald-400 mt-0.5 block">
                {regression?.is_pre_user_impact ? 'Detected Pre-User Impact' : 'Post-Impact Alert'}
              </span>
            </div>
          </div>
        </div>

        {/* Quick Baseline vs Current Metrics Bar */}
        {baseline && (
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-3 border-t border-slate-800/80 text-xs">
            <div className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="text-slate-400 block text-[10px] uppercase">Baseline P50</span>
              <span className="font-mono text-slate-200 font-semibold">{baseline.median_execution_time_ms} ms</span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="text-slate-400 block text-[10px] uppercase">Current P50</span>
              <span className="font-mono text-rose-400 font-extrabold">{plan_diff.after.execution_time_ms} ms</span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="text-slate-400 block text-[10px] uppercase">Baseline P95</span>
              <span className="font-mono text-slate-200 font-semibold">{baseline.p95_execution_time_ms} ms</span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="text-slate-400 block text-[10px] uppercase">Current P95</span>
              <span className="font-mono text-rose-400 font-extrabold">{regression?.current_p95_ms || 612.0} ms</span>
            </div>
          </div>
        )}
      </div>

      {/* Latency History Chart */}
      <div className="glass-panel p-5 rounded-xl border border-slate-800">
        <h3 className="text-sm font-bold text-slate-100 mb-1">Execution Latency & Tail P95 Degradation Timeline</h3>
        <p className="text-xs text-slate-400 mb-4">Historical observations leading up to post-release REL_018 plan degradation</p>
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={timelineData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="label" stroke="#64748b" fontSize={11} />
              <YAxis stroke="#64748b" fontSize={11} unit=" ms" />
              <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }} />
              <Line type="monotone" dataKey="time" stroke="#f43f5e" strokeWidth={3} name="P50 Execution Time (ms)" dot={{ r: 4 }} />
              <Line type="monotone" dataKey="p95" stroke="#fbbf24" strokeWidth={2} strokeDasharray="5 5" name="P95 Tail Latency (ms)" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Plan Diff Comparison Visualizer */}
      <PlanDiffViewer comparison={comparison} />

      {/* Itemized Evidence Audit Panel */}
      {regression && (
        <EvidencePanel
          evidences={regression.evidences}
          likelyCause={regression.likely_cause}
        />
      )}
    </div>
  );
};
