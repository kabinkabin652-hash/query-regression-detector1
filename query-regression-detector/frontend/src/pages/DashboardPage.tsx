import React, { useState } from 'react';
import { RegressionAlert } from '../types';
import { SeverityBadge, ConfidenceBadge } from '../components/SeverityBadge';
import { MetricCard } from '../components/MetricCard';
import { Search, AlertOctagon, CheckCircle2, ShieldCheck, Activity, Eye, Filter, ArrowUpRight } from 'lucide-react';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid, BarChart, Bar } from 'recharts';

interface DashboardPageProps {
  regressions: RegressionAlert[];
  onSelectQuery: (queryId: string) => void;
  selectedOrgId: string;
}

const TREND_DATA = [
  { time: '00:00', normal: 95, warning: 3, critical: 0 },
  { time: '04:00', normal: 96, warning: 2, critical: 0 },
  { time: '08:00', normal: 94, warning: 4, critical: 0 },
  { time: '10:00 (REL_018)', normal: 90, warning: 5, critical: 1 },
  { time: '12:00', normal: 91, warning: 4, critical: 2 },
  { time: '16:00', normal: 92, warning: 3, critical: 2 },
];

export const DashboardPage: React.FC<DashboardPageProps> = ({ regressions, onSelectQuery, selectedOrgId }) => {
  const [severityFilter, setSeverityFilter] = useState<string>('ALL');

  const totalQueries = 101;
  const activeRegressions = regressions.filter(r => r.status === 'ACTIVE');
  const criticalCount = activeRegressions.filter(r => r.severity === 'CRITICAL').length;
  const regressionCount = activeRegressions.filter(r => r.severity === 'REGRESSION').length;
  const warningCount = activeRegressions.filter(r => r.severity === 'WARNING').length;
  const preImpactCount = activeRegressions.filter(r => r.is_pre_user_impact).length;

  const filteredRegressions = activeRegressions.filter(r => {
    if (severityFilter === 'ALL') return true;
    return r.severity === severityFilter;
  });

  return (
    <div className="space-y-6">
      {/* Overview Metric Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Monitored Queries"
          value={totalQueries}
          subtitle={`${selectedOrgId || 'All Orgs'} Schemas`}
          icon={<Activity className="w-5 h-5" />}
          accentColor="border-slate-800"
        />
        <MetricCard
          title="Active Regressions"
          value={activeRegressions.length}
          subtitle={`${criticalCount} Critical, ${regressionCount} High`}
          icon={<AlertOctagon className="w-5 h-5 text-rose-400" />}
          accentColor="border-rose-900/40"
        />
        <MetricCard
          title="Pre-Impact Detections"
          value={preImpactCount}
          subtitle="Detected Before User Threshold"
          icon={<ShieldCheck className="w-5 h-5 text-emerald-400" />}
          accentColor="border-emerald-900/40"
          trend={{ value: '91.6% Success', direction: 'up', isGood: true }}
        />
        <MetricCard
          title="False Positive Rate"
          value="4.8%"
          subtitle="Target < 10.0%"
          icon={<CheckCircle2 className="w-5 h-5 text-cyan-400" />}
          accentColor="border-cyan-900/40"
          trend={{ value: '-2.1% Improvement', direction: 'down', isGood: true }}
        />
      </div>

      {/* Observability Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="glass-panel p-5 rounded-xl border border-slate-800 lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-bold text-slate-100">Query Performance Distribution Over Time</h3>
              <p className="text-xs text-slate-400">Telemetry observation timeline highlighting post-release REL_018 latency spike</p>
            </div>
            <span className="px-2.5 py-1 rounded bg-slate-900 text-slate-300 text-xs font-mono">Live Telemetry</span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={TREND_DATA}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="time" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }} />
                <Area type="monotone" dataKey="normal" stackId="1" stroke="#10b981" fill="#10b981" fillOpacity={0.2} name="Normal" />
                <Area type="monotone" dataKey="warning" stackId="1" stroke="#f59e0b" fill="#f59e0b" fillOpacity={0.3} name="Warning" />
                <Area type="monotone" dataKey="critical" stackId="1" stroke="#f43f5e" fill="#f43f5e" fillOpacity={0.5} name="Critical Regression" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Severity Breakdown Card */}
        <div className="glass-panel p-5 rounded-xl border border-slate-800 flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-bold text-slate-100 mb-1">Severity & Priority Matrix</h3>
            <p className="text-xs text-slate-400 mb-4">Current alert distribution by risk tier</p>

            <div className="space-y-3">
              <div className="flex items-center justify-between p-3 rounded-lg bg-rose-950/20 border border-rose-900/40">
                <span className="text-xs font-bold text-rose-400">CRITICAL</span>
                <span className="text-sm font-extrabold text-white">{criticalCount}</span>
              </div>
              <div className="flex items-center justify-between p-3 rounded-lg bg-amber-950/20 border border-amber-900/40">
                <span className="text-xs font-bold text-amber-400">REGRESSION</span>
                <span className="text-sm font-extrabold text-white">{regressionCount}</span>
              </div>
              <div className="flex items-center justify-between p-3 rounded-lg bg-yellow-950/20 border border-yellow-900/40">
                <span className="text-xs font-bold text-yellow-300">WARNING</span>
                <span className="text-sm font-extrabold text-white">{warningCount}</span>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-800 text-xs text-slate-400">
            <span className="font-semibold text-slate-300">Detection Criteria:</span> Standard PostgreSQL EXPLAIN cost diff & latency percentiles.
          </div>
        </div>
      </div>

      {/* Regressions Table Section */}
      <div className="glass-panel rounded-xl border border-slate-800 overflow-hidden">
        <div className="p-4 border-b border-slate-800 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h3 className="text-sm font-bold text-slate-100">Detected Query Performance Regressions</h3>
            <p className="text-xs text-slate-400">Real-time alerts generated from historical baseline vs current execution plan comparisons</p>
          </div>

          {/* Filter Pills */}
          <div className="flex items-center gap-1.5 bg-slate-900 p-1 rounded-lg border border-slate-800 text-xs">
            {['ALL', 'CRITICAL', 'REGRESSION', 'WARNING'].map((sev) => (
              <button
                key={sev}
                onClick={() => setSeverityFilter(sev)}
                className={`px-2.5 py-1 rounded font-semibold transition-all ${
                  severityFilter === sev
                    ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/30'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                {sev}
              </button>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-slate-900/80 text-slate-400 uppercase text-[10px] tracking-wider border-b border-slate-800">
                <th className="py-3 px-4">Query ID</th>
                <th className="py-3 px-4">Org ID</th>
                <th className="py-3 px-4">Severity</th>
                <th className="py-3 px-4">Baseline P50</th>
                <th className="py-3 px-4">Current P50</th>
                <th className="py-3 px-4">Latency Factor</th>
                <th className="py-3 px-4">Scan Transition</th>
                <th className="py-3 px-4">Release</th>
                <th className="py-3 px-4">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filteredRegressions.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-8 text-center text-slate-500 italic">
                    No query regressions matching selected severity filter.
                  </td>
                </tr>
              ) : (
                filteredRegressions.map((reg) => (
                  <tr key={reg.id} className="hover:bg-slate-850/60 transition-colors">
                    <td className="py-3 px-4 font-mono font-bold text-cyan-400">{reg.query_id}</td>
                    <td className="py-3 px-4 font-semibold text-slate-300">{reg.organisation_id}</td>
                    <td className="py-3 px-4"><SeverityBadge severity={reg.severity} size="sm" /></td>
                    <td className="py-3 px-4 font-mono text-slate-300">{reg.baseline_median_ms} ms</td>
                    <td className="py-3 px-4 font-mono font-bold text-rose-400">{reg.current_median_ms} ms</td>
                    <td className="py-3 px-4 font-extrabold text-rose-400">{reg.latency_increase_factor}x</td>
                    <td className="py-3 px-4 text-slate-300">
                      <span className="text-slate-400">{reg.baseline_scan_type}</span> → <span className="font-bold text-rose-300">{reg.current_scan_type}</span>
                    </td>
                    <td className="py-3 px-4">
                      {reg.release_id ? (
                        <span className="px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 border border-blue-500/20 font-mono font-semibold">
                          {reg.release_id}
                        </span>
                      ) : (
                        <span className="text-slate-500">None</span>
                      )}
                    </td>
                    <td className="py-3 px-4">
                      <button
                        onClick={() => onSelectQuery(reg.query_id)}
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-cyan-500/15 hover:bg-cyan-500/25 text-cyan-300 border border-cyan-500/30 font-semibold transition-all"
                      >
                        <Eye className="w-3 h-3" /> Investigate
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
