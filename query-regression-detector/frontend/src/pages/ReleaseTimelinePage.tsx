import React, { useEffect, useState } from 'react';
import { ReleaseItem, RegressionAlert } from '../types';
import { api } from '../services/api';
import { GitCommit, Clock, AlertTriangle, Layers, Calendar, CheckCircle2, ChevronRight } from 'lucide-react';

interface ReleaseTimelinePageProps {
  userEmail: string;
  selectedOrgId: string;
  onSelectQuery: (queryId: string) => void;
}

export const ReleaseTimelinePage: React.FC<ReleaseTimelinePageProps> = ({ userEmail, selectedOrgId, onSelectQuery }) => {
  const [releases, setReleases] = useState<ReleaseItem[]>([]);
  const [regressions, setRegressions] = useState<RegressionAlert[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    async function loadTimeline() {
      setLoading(true);
      try {
        const [rels, regs] = await Promise.all([
          api.getReleases(userEmail, selectedOrgId),
          api.getRegressions(userEmail, selectedOrgId)
        ]);
        setReleases(rels);
        setRegressions(regs);
      } catch (err) {
        console.error('Failed to load release timeline', err);
      } finally {
        setLoading(false);
      }
    }
    loadTimeline();
  }, [userEmail, selectedOrgId]);

  // Demo event timeline entries
  const timelineEvents = [
    { time: '09:00', event: 'Release REL_017 Deployed', type: 'RELEASE', desc: 'Standard maintenance release: dependency updates.', color: 'text-blue-400', border: 'border-blue-500/30' },
    { time: '09:20', event: 'Normal Query Latency Confirmed', type: 'METRIC', desc: 'Query QRY_042 baseline verified at 82.0 ms (Index Scan).', color: 'text-emerald-400', border: 'border-emerald-500/30' },
    { time: '10:00', event: 'Release REL_018 Deployed', type: 'RELEASE', desc: 'Core release: updated database ORM models and query parameters.', color: 'text-purple-400', border: 'border-purple-500/30' },
    { time: '10:05', event: 'Table Statistics Snapshot Age: 18 Days', type: 'STATS', desc: 'Table statistics snapshot stale threshold flagged (18 days old).', color: 'text-yellow-400', border: 'border-yellow-500/30' },
    { time: '10:12', event: 'PostgreSQL Plan Changed (Index Scan → Seq Scan)', type: 'PLAN', desc: 'Query optimizer shifted scan strategy to Sequential Scan on orders table.', color: 'text-rose-400', border: 'border-rose-500/30' },
    { time: '10:15', event: 'Execution Latency Increased 4.2x (345 ms)', type: 'LATENCY', desc: 'P95 latency surged from 120 ms to 612 ms.', color: 'text-rose-400', border: 'border-rose-500/30' },
    { time: '10:17', event: 'CRITICAL REGRESSION Alert Raised (QRY_042)', type: 'ALERT', desc: 'Detector generated high-confidence evidence alert 22 minutes post-release.', color: 'text-rose-400', border: 'border-rose-500/30' },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-bold text-slate-100 flex items-center gap-2">
          <GitCommit className="w-5 h-5 text-cyan-400" /> Release & Database Event Timeline Correlation
        </h2>
        <p className="text-xs text-slate-400 mt-0.5">
          Correlate software deployments, schema changes, and statistics updates directly with detected query plan regressions.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Chronological Event Feed */}
        <div className="glass-panel p-5 rounded-xl border border-slate-800 lg:col-span-2 space-y-4">
          <h3 className="text-sm font-bold text-slate-100 flex items-center gap-2">
            <Clock className="w-4 h-4 text-cyan-400" /> Event Correlation Sequence (REL_018 Incident Flow)
          </h3>

          <div className="relative border-l-2 border-slate-800 ml-3 pl-6 space-y-6">
            {timelineEvents.map((item, index) => (
              <div key={index} className="relative group">
                <span className={`absolute -left-[31px] top-0.5 w-3.5 h-3.5 rounded-full bg-slate-900 border-2 ${item.border}`} />
                <div className="p-3.5 rounded-lg bg-slate-900/60 border border-slate-800 hover:border-slate-700 transition-all text-xs space-y-1">
                  <div className="flex items-center justify-between">
                    <span className={`font-bold ${item.color}`}>{item.event}</span>
                    <span className="font-mono text-slate-400 text-[11px]">{item.time}</span>
                  </div>
                  <p className="text-slate-300 leading-relaxed">{item.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Registered Releases Side Card */}
        <div className="glass-panel p-5 rounded-xl border border-slate-800 space-y-4">
          <h3 className="text-sm font-bold text-slate-100 flex items-center gap-2">
            <Layers className="w-4 h-4 text-purple-400" /> Registered Releases ({selectedOrgId || 'All Orgs'})
          </h3>

          {releases.length === 0 ? (
            <p className="text-xs text-slate-500 italic">No releases found for organization.</p>
          ) : (
            <div className="space-y-3">
              {releases.map((rel) => (
                <div key={rel.id} className="p-3.5 rounded-lg bg-slate-900 border border-slate-800 text-xs space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-bold text-cyan-400 text-sm">{rel.id}</span>
                    <span className="px-2 py-0.5 rounded bg-blue-500/10 text-blue-300 font-mono text-[10px]">{rel.version}</span>
                  </div>
                  <p className="text-slate-300">{rel.description}</p>
                  <div className="text-[10px] text-slate-500 flex items-center justify-between pt-2 border-t border-slate-800">
                    <span>Deployed: {new Date(rel.deployed_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                    <span className="text-rose-400 font-semibold">1 Correlated Alert</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
