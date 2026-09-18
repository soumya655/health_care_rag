import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ListChecks, CheckCircle2, FileQuestion, AlertTriangle,
  Shield, Lock, Scale, BookOpen, Clock, ArrowRight,
  Sparkles, Activity, FileText, GitMerge, Cpu
} from 'lucide-react';
import { fetchDashboardStats, fetchHealth } from '../services/api';

export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState<any>(null);
  const [health, setHealth] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [s, h] = await Promise.all([fetchDashboardStats(), fetchHealth()]);
      setStats(s);
      setHealth(h);
    } catch (e) {
      console.error("Dashboard data load error:", e);
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    {
      title: "Total Requirements",
      value: stats?.total_requirements || 0,
      icon: ListChecks,
      color: "text-cyan-400",
      bg: "bg-cyan-950/40 border-cyan-800/60",
      link: "/requirements"
    },
    {
      title: "Approved & Baselined",
      value: stats?.approved_requirements || 0,
      icon: CheckCircle2,
      color: "text-emerald-400",
      bg: "bg-emerald-950/40 border-emerald-800/60",
      link: "/approvals"
    },
    {
      title: "Draft / Under Review",
      value: stats?.draft_requirements || 0,
      icon: FileQuestion,
      color: "text-amber-400",
      bg: "bg-amber-950/40 border-amber-800/60",
      link: "/requirements"
    },
    {
      title: "Needs Clarification",
      value: stats?.clarification_required_requirements || 0,
      icon: AlertTriangle,
      color: "text-orange-400",
      bg: "bg-orange-950/40 border-orange-800/60",
      link: "/analysis"
    },
    {
      title: "High-Risk Hazards",
      value: stats?.high_risk_requirements || 0,
      icon: AlertTriangle,
      color: "text-rose-400",
      bg: "bg-rose-950/40 border-rose-800/60",
      link: "/risk"
    },
    {
      title: "Security Safeguards",
      value: stats?.security_findings || 0,
      icon: Lock,
      color: "text-blue-400",
      bg: "bg-blue-950/40 border-blue-800/60",
      link: "/security"
    },
    {
      title: "Privacy Controls",
      value: stats?.privacy_findings || 0,
      icon: Shield,
      color: "text-teal-400",
      bg: "bg-teal-950/40 border-teal-800/60",
      link: "/privacy"
    },
    {
      title: "Compliance Gaps",
      value: stats?.compliance_gaps || 0,
      icon: Scale,
      color: "text-purple-400",
      bg: "bg-purple-950/40 border-purple-800/60",
      link: "/compliance"
    }
  ];

  return (
    <div className="p-8 space-y-8 max-w-7xl mx-auto">
      {/* Hero Banner */}
      <div className="glass-panel p-6 rounded-2xl relative overflow-hidden border border-slate-800">
        <div className="absolute top-0 right-0 w-96 h-96 bg-cyan-600/10 rounded-full blur-3xl pointer-events-none" />
        <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-cyan-950 text-cyan-300 border border-cyan-800 text-xs font-semibold">
              <Cpu className="w-3.5 h-3.5" />
              Air-Gapped Local Inference • Model: {health?.ollama?.target_model || 'qwen2.5:3b'}
            </div>
            <h2 className="text-2xl md:text-3xl font-bold text-slate-100 tracking-tight">
              Healthcare Requirements & SDLC Intelligence
            </h2>
            <p className="text-sm text-slate-300 max-w-2xl leading-relaxed">
              Multi-agent requirements elicitation, ISO 29148 quality validation, HIPAA/FDA compliance checks, and deterministic MCDA SDLC decision framework grounded in a 58-document curated healthcare knowledge base.
            </p>
          </div>

          <div className="flex flex-wrap gap-3 shrink-0">
            <button
              onClick={() => navigate('/chat')}
              className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-semibold shadow-lg shadow-cyan-950 flex items-center gap-2 transition-all cursor-pointer"
            >
              <Sparkles className="w-4 h-4" />
              <span>Analyze New Prompt</span>
            </button>
            <button
              onClick={() => navigate('/interview')}
              className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 flex items-center gap-2 transition-all cursor-pointer"
            >
              <Activity className="w-4 h-4 text-cyan-400" />
              <span>Adaptive Interview</span>
            </button>
          </div>
        </div>
      </div>

      {/* Persisted Metrics Grid */}
      <div className="space-y-3">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          Live Persisted Health Informatics Metrics
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {statCards.map((c, i) => {
            const Icon = c.icon;
            return (
              <div
                key={i}
                onClick={() => navigate(c.link)}
                className={`glass-card p-4 rounded-xl border ${c.bg} transition-all cursor-pointer hover:scale-[1.02] flex flex-col justify-between`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs text-slate-400 font-medium">{c.title}</span>
                  <Icon className={`w-4 h-4 ${c.color}`} />
                </div>
                <div className="text-2xl font-bold text-slate-100 font-mono">
                  {loading ? "--" : c.value}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Two Column Layout: Quick Workflows & Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Knowledge & SDLC Quick Access (2 cols) */}
        <div className="lg:col-span-2 space-y-4">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Automated Engineering Pipelines
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div
              onClick={() => navigate('/sdlc')}
              className="glass-card p-5 rounded-xl border border-slate-800 hover:border-cyan-500/40 cursor-pointer transition-all space-y-3"
            >
              <div className="p-2.5 bg-blue-950/60 rounded-lg w-fit border border-blue-800/60">
                <GitMerge className="w-5 h-5 text-blue-400" />
              </div>
              <h4 className="font-semibold text-slate-100 text-sm">Deterministic SDLC Decision Engine</h4>
              <p className="text-xs text-slate-400 leading-relaxed">
                Derive project risk factors and calculate mathematical suitability scores across Agile, DevSecOps, V-Model, and hybrid approaches with Qwen explanations.
              </p>
              <div className="text-cyan-400 text-xs font-medium flex items-center gap-1">
                <span>Configure Factors & Workflow</span> <ArrowRight className="w-3.5 h-3.5" />
              </div>
            </div>

            <div
              onClick={() => navigate('/knowledge')}
              className="glass-card p-5 rounded-xl border border-slate-800 hover:border-cyan-500/40 cursor-pointer transition-all space-y-3"
            >
              <div className="p-2.5 bg-cyan-950/60 rounded-lg w-fit border border-cyan-800/60">
                <BookOpen className="w-5 h-5 text-cyan-400" />
              </div>
              <h4 className="font-semibold text-slate-100 text-sm">Curated Healthcare Knowledge Base</h4>
              <p className="text-xs text-slate-400 leading-relaxed">
                Explore 58 authoritative documents across Healthcare, Security, Privacy, Compliance, Interoperability, and IEEE 29148 requirements templates.
              </p>
              <div className="text-cyan-400 text-xs font-medium flex items-center gap-1">
                <span>Browse {stats?.knowledge_base_documents || 58} Documents ({stats?.knowledge_base_vector_chunks || 221} chunks)</span> <ArrowRight className="w-3.5 h-3.5" />
              </div>
            </div>
          </div>
        </div>

        {/* Audit Log / Recent Activity (1 col) */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Audit Reconstruction Trail
            </h3>
            <button
              onClick={() => navigate('/audit')}
              className="text-[11px] text-cyan-400 hover:text-cyan-300 cursor-pointer"
            >
              View Full Log
            </button>
          </div>

          <div className="glass-panel p-4 rounded-xl border border-slate-800 space-y-3 max-h-[340px] overflow-y-auto">
            {loading ? (
              <p className="text-xs text-slate-500">Loading audit events...</p>
            ) : stats?.recent_activity?.length > 0 ? (
              stats.recent_activity.map((act: any, idx: number) => (
                <div key={idx} className="border-b border-slate-800/80 pb-2.5 last:border-b-0 last:pb-0 space-y-1">
                  <div className="flex items-center justify-between text-[11px]">
                    <span className="font-semibold text-slate-200">{act.action}</span>
                    <span className="text-[10px] text-slate-500 flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      {new Date(act.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </span>
                  </div>
                  <p className="text-[10px] text-slate-400 truncate">
                    Actor: {act.user_id} • Target: {act.target || 'System'}
                  </p>
                </div>
              ))
            ) : (
              <p className="text-xs text-slate-500">No recent audit events recorded.</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
