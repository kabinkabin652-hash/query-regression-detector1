import React from 'react';
import { LayoutDashboard, Search, GitCommit, Award, ShieldCheck, Database } from 'lucide-react';

export type NavTab = 'dashboard' | 'query' | 'releases' | 'evaluation';

interface SidebarProps {
  activeTab: NavTab;
  onTabChange: (tab: NavTab) => void;
  activeQueryId: string;
}

export const Sidebar: React.FC<SidebarProps> = ({ activeTab, onTabChange, activeQueryId }) => {
  const navItems = [
    { id: 'dashboard', label: 'Overview Dashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
    { id: 'query', label: `Query Investigation ${activeQueryId ? `(${activeQueryId})` : ''}`, icon: <Search className="w-4 h-4" /> },
    { id: 'releases', label: 'Release Timeline', icon: <GitCommit className="w-4 h-4" /> },
    { id: 'evaluation', label: 'Evaluation & Benchmarks', icon: <Award className="w-4 h-4" /> },
  ];

  return (
    <aside className="w-64 glass-panel border-r border-slate-800 flex flex-col justify-between shrink-0 min-h-[calc(100vh-65px)]">
      <div className="p-4 space-y-6">
        <div>
          <p className="px-3 text-[10px] font-bold uppercase tracking-wider text-slate-500 mb-2">Navigation</p>
          <nav className="space-y-1">
            {navItems.map((item) => (
              <button
                key={item.id}
                onClick={() => onTabChange(item.id as NavTab)}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-xs font-medium transition-all ${
                  activeTab === item.id
                    ? 'bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 font-semibold shadow-sm'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-850'
                }`}
              >
                {item.icon}
                <span>{item.label}</span>
              </button>
            ))}
          </nav>
        </div>

        <div className="pt-4 border-t border-slate-800/80">
          <p className="px-3 text-[10px] font-bold uppercase tracking-wider text-slate-500 mb-2">Integrations</p>
          <div className="space-y-2 px-3 text-xs text-slate-400">
            <div className="flex items-center gap-2 text-slate-300">
              <Database className="w-3.5 h-3.5 text-cyan-400" />
              <span>PostgreSQL EXPLAIN</span>
            </div>
            <div className="flex items-center gap-2 text-slate-300">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
              <span>CI/CD Pipeline Gate</span>
            </div>
          </div>
        </div>
      </div>

      <div className="p-4 border-t border-slate-800 bg-slate-950/40 text-[11px] text-slate-500">
        <p className="font-medium text-slate-400">Privacy & Minimization</p>
        <p className="mt-0.5 leading-relaxed">No personal identifiable information (PII) collected or stored.</p>
      </div>
    </aside>
  );
};
