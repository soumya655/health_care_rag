import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, MessageSquareText, Users, FileText, BookOpen,
  ListChecks, ShieldCheck, Lock, Scale, AlertTriangle,
  GitMerge, Workflow, FileCode2, Network, CheckCircle2,
  History, Settings, Cpu
} from 'lucide-react';

interface SidebarProps {
  ollamaStatus: {
    available: boolean;
    model: string;
  };
}

export const Sidebar: React.FC<SidebarProps> = ({ ollamaStatus }) => {
  const navSections = [
    {
      group: "Core Workflow",
      items: [
        { to: "/", label: "Use Case Analyzer", icon: MessageSquareText },
        { to: "/dashboard", label: "Operations Dashboard", icon: LayoutDashboard },
        { to: "/interview", label: "Stakeholder Interview", icon: Users },
      ]
    },
    {
      group: "Requirements & Knowledge",
      items: [
        { to: "/requirements", label: "Requirements Registry", icon: ListChecks },
        { to: "/documents", label: "Document Ingestion", icon: FileText },
        { to: "/knowledge", label: "Knowledge Base (58)", icon: BookOpen },
        { to: "/analysis", label: "Quality & Ambiguity", icon: ShieldCheck },
      ]
    },
    {
      group: "Governance & Safety",
      items: [
        { to: "/security", label: "Security & RBAC", icon: Lock },
        { to: "/privacy", label: "Privacy & Consent", icon: ShieldCheck },
        { to: "/compliance", label: "Compliance & HIPAA", icon: Scale },
        { to: "/risk", label: "Risk Register", icon: AlertTriangle },
      ]
    },
    {
      group: "Engineering & SDLC",
      items: [
        { to: "/sdlc", label: "SDLC Decision Engine", icon: GitMerge },
        { to: "/sdlc/workflow", label: "SDLC Workflow", icon: Workflow },
        { to: "/artifacts", label: "Artifacts (SRS/US)", icon: FileCode2 },
        { to: "/traceability", label: "Traceability Matrix", icon: Network },
      ]
    },
    {
      group: "Verification & System",
      items: [
        { to: "/approvals", label: "Approval Center", icon: CheckCircle2 },
        { to: "/audit", label: "Audit Log & Forensics", icon: History },
        { to: "/evaluation", label: "Evaluation & Benchmarks", icon: Settings },
      ]
    }
  ];

  return (
    <aside className="w-64 bg-slate-950/90 border-r border-slate-800 flex flex-col h-screen fixed top-0 left-0 z-40">
      {/* Brand Header */}
      <div className="p-4 border-b border-slate-800 flex items-center gap-3">
        <div className="p-2 bg-gradient-to-tr from-cyan-600 to-blue-600 rounded-lg shadow-lg shadow-cyan-900/30">
          <Cpu className="w-5 h-5 text-white animate-pulse" />
        </div>
        <div>
          <h1 className="font-bold text-sm tracking-wide text-slate-100 flex items-center gap-1.5">
            HEALTHCARE <span className="text-cyan-400">RAG</span>
          </h1>
          <p className="text-[10px] text-slate-400 uppercase tracking-wider">SDLC & Requirements</p>
        </div>
      </div>

      {/* Navigation Links */}
      <div className="flex-1 overflow-y-auto px-3 py-4 space-y-5">
        {navSections.map((section, idx) => (
          <div key={idx} className="space-y-1">
            <h3 className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 px-2.5 mb-1.5">
              {section.group}
            </h3>
            {section.items.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/"}
                  className={({ isActive }) =>
                    `flex items-center gap-2.5 px-2.5 py-1.5 rounded-md text-xs font-medium transition-all ${
                      isActive
                        ? "bg-cyan-500/15 text-cyan-300 border-l-2 border-cyan-400 font-semibold shadow-inner"
                        : "text-slate-300 hover:text-slate-100 hover:bg-slate-900/60"
                    }`
                  }
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  <span className="truncate">{item.label}</span>
                </NavLink>
              );
            })}
          </div>
        ))}
      </div>

      {/* Local Ollama Hardware/Model Indicator */}
      <div className="p-3 border-t border-slate-800/80 bg-slate-950">
        <div className="flex items-center justify-between text-[11px] mb-1">
          <span className="text-slate-400 flex items-center gap-1.5">
            <span className={`w-2 h-2 rounded-full ${ollamaStatus.available ? "bg-emerald-400 shadow-[0_0_8px_#34d399]" : "bg-rose-500"}`} />
            Local Ollama
          </span>
          <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-cyan-300 font-mono">
            {ollamaStatus.model || 'qwen2.5:3b'}
          </span>
        </div>
        <p className="text-[9px] text-slate-400">Zero Cloud LLM • 100% On-Premise Air-Gapped</p>
      </div>
    </aside>
  );
};
