import React from 'react';
import { User } from '../types';
import { Shield, Zap, UserCheck, Building2, Play } from 'lucide-react';

interface HeaderProps {
  currentUser: User;
  onUserChange: (user: User) => void;
  selectedOrgId: string;
  onOrgChange: (orgId: string) => void;
  orgs: { id: string; name: string }[];
  onTriggerDemo: () => void;
  onTriggerAnalysis: () => void;
  isAnalyzing: boolean;
}

const MOCK_USERS: User[] = [
  { email: 'admin@example.local', role: 'Platform Admin', organisation_id: null },
  { email: 'org1@example.local', role: 'Organisation Admin', organisation_id: 'ORG_001' },
  { email: 'developer@example.local', role: 'Developer', organisation_id: 'ORG_001' },
  { email: 'partner@example.local', role: 'External Partner / Read-only', organisation_id: 'ORG_001' },
];

export const Header: React.FC<HeaderProps> = ({
  currentUser,
  onUserChange,
  selectedOrgId,
  onOrgChange,
  orgs,
  onTriggerDemo,
  onTriggerAnalysis,
  isAnalyzing
}) => {
  return (
    <header className="glass-panel border-b border-slate-800 sticky top-0 z-40 px-6 py-3.5 flex flex-wrap items-center justify-between gap-4">
      <div className="flex items-center gap-3">
        <div className="p-2 rounded-xl bg-gradient-to-tr from-cyan-600 to-blue-600 text-white shadow-lg shadow-cyan-500/20">
          <Zap className="w-5 h-5 fill-current" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-lg font-bold tracking-tight text-white">Query Regression Detector</h1>
            <span className="px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 rounded">
              Multi-Tenant SaaS
            </span>
          </div>
          <p className="text-xs text-slate-400">PostgreSQL Execution Plan & Latency Anomaly Intelligence</p>
        </div>
      </div>

      <div className="flex items-center gap-3 flex-wrap">
        {/* Instant Demo Launch Button */}
        <button
          onClick={onTriggerDemo}
          className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-gradient-to-r from-amber-500 to-rose-600 text-white text-xs font-bold shadow-md shadow-amber-500/20 hover:brightness-110 transition-all"
          title="Jump directly to QRY_042 DEMO regression alert under ORG_001 post-release REL_018"
        >
          <Play className="w-3.5 h-3.5 fill-current" />
          Instant Demo (QRY_042)
        </button>

        {/* Trigger Analysis Button */}
        <button
          onClick={onTriggerAnalysis}
          disabled={isAnalyzing}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-semibold transition-all disabled:opacity-50"
        >
          <Zap className={`w-3.5 h-3.5 text-cyan-400 ${isAnalyzing ? 'animate-spin' : ''}`} />
          {isAnalyzing ? 'Analyzing...' : 'Run Analysis'}
        </button>

        {/* Organisation Selector */}
        <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300">
          <Building2 className="w-3.5 h-3.5 text-slate-400" />
          <select
            value={selectedOrgId}
            onChange={(e) => onOrgChange(e.target.value)}
            className="bg-transparent text-slate-200 font-medium focus:outline-none cursor-pointer"
            disabled={currentUser.role !== 'Platform Admin'}
          >
            <option value="" className="bg-slate-900">All Organisations (Admin)</option>
            {orgs.map((o) => (
              <option key={o.id} value={o.id} className="bg-slate-900">
                {o.id} - {o.name}
              </option>
            ))}
          </select>
        </div>

        {/* RBAC Role Switcher */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-900/90 border border-slate-800 text-xs">
          <UserCheck className="w-3.5 h-3.5 text-purple-400" />
          <span className="text-slate-400 font-medium">Role:</span>
          <select
            value={currentUser.email}
            onChange={(e) => {
              const u = MOCK_USERS.find(user => user.email === e.target.value);
              if (u) onUserChange(u);
            }}
            className="bg-transparent text-purple-300 font-semibold focus:outline-none cursor-pointer"
          >
            {MOCK_USERS.map((u) => (
              <option key={u.email} value={u.email} className="bg-slate-900">
                {u.role} ({u.email})
              </option>
            ))}
          </select>
        </div>
      </div>
    </header>
  );
};
