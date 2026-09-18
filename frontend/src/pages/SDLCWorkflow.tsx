import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Workflow, CheckCircle2, Shield, Lock, FileCheck,
  AlertCircle, ArrowRight, ArrowLeft, Users, ChevronDown, ChevronUp
} from 'lucide-react';
import { getLatestSDLC } from '../services/api';

export const SDLCWorkflow: React.FC = () => {
  const navigate = useNavigate();
  const [recommendation, setRecommendation] = useState<any>(null);
  const [expandedPhase, setExpandedPhase] = useState<number | null>(1);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadWorkflow();
  }, []);

  const loadWorkflow = async () => {
    try {
      setLoading(true);
      const data = await getLatestSDLC();
      setRecommendation(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const phases = recommendation?.recommended_workflow_phases || [];

  return (
    <div className="p-8 max-w-6xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <button
            onClick={() => navigate('/sdlc')}
            className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 mb-2 cursor-pointer"
          >
            <ArrowLeft className="w-4 h-4" /> Back to SDLC Recommendation
          </button>
          <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <Workflow className="w-5 h-5 text-cyan-400" />
            Project-Specific SDLC Lifecycle Pipeline
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Governing methodology: <strong className="text-cyan-300">{recommendation?.recommended_model || 'DevSecOps + V-Model'}</strong> • 8 Healthcare Phases with Mandatory Human Approval Gates.
          </p>
        </div>

        <button
          onClick={() => navigate('/artifacts')}
          className="px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold flex items-center gap-2 shadow-md cursor-pointer"
        >
          <span>Generate Project SRS</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>

      {/* Visual Pipeline Flowchart */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-6">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <h3 className="font-bold text-xs text-slate-200 uppercase tracking-wider">
            Sequential Phase Execution & Human Verification Gates
          </h3>
          <span className="text-[11px] text-slate-400">Click any phase to inspect criteria and activities</span>
        </div>

        {/* Phase Accordion */}
        <div className="space-y-3">
          {phases.map((p: any) => {
            const isExpanded = expandedPhase === p.phase_number;
            return (
              <div
                key={p.phase_number}
                className={`rounded-xl border transition-all overflow-hidden ${
                  isExpanded
                    ? 'bg-slate-900/90 border-cyan-500/50 shadow-lg'
                    : 'bg-slate-900/40 border-slate-800 hover:border-slate-700'
                }`}
              >
                {/* Phase Header Bar */}
                <div
                  onClick={() => setExpandedPhase(isExpanded ? null : p.phase_number)}
                  className="p-4 flex items-center justify-between cursor-pointer"
                >
                  <div className="flex items-center gap-3">
                    <span className={`w-7 h-7 rounded-full flex items-center justify-center font-bold text-xs font-mono ${
                      isExpanded
                        ? 'bg-cyan-600 text-white shadow-md'
                        : 'bg-slate-800 text-slate-300'
                    }`}>
                      {p.phase_number}
                    </span>
                    <div>
                      <h4 className="font-bold text-xs text-slate-100">{p.phase_name}</h4>
                      <p className="text-[10px] text-slate-400">
                        Roles: {p.responsible_roles?.join(", ") || "Clinical Engineers"}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    <span className="text-[10px] px-2.5 py-1 rounded bg-amber-950/80 text-amber-300 border border-amber-800 font-semibold flex items-center gap-1">
                      <Lock className="w-3 h-3" /> Gate: {p.human_approval_gate}
                    </span>
                    {isExpanded ? <ChevronUp className="w-4 h-4 text-slate-400" /> : <ChevronDown className="w-4 h-4 text-slate-400" />}
                  </div>
                </div>

                {/* Expanded Details */}
                {isExpanded && (
                  <div className="p-5 border-t border-slate-800/80 bg-slate-950/50 space-y-4 text-xs">
                    {/* Key Activities & Roles */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <span className="text-[11px] font-semibold text-slate-300 uppercase tracking-wider block">
                          Phase Key Activities:
                        </span>
                        <ul className="space-y-1 text-slate-300 list-disc list-inside">
                          {p.key_activities?.map((act: string, i: number) => (
                            <li key={i}>{act}</li>
                          ))}
                        </ul>
                      </div>

                      <div className="space-y-2">
                        <span className="text-[11px] font-semibold text-slate-300 uppercase tracking-wider block">
                          Mandatory Deliverables:
                        </span>
                        <div className="flex flex-wrap gap-1.5">
                          {p.deliverables?.map((d: string, i: number) => (
                            <span key={i} className="px-2 py-1 rounded bg-cyan-950 text-cyan-300 border border-cyan-800 text-[11px] font-mono">
                              {d}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>

                    {/* Security & Testing Grid */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-3 border-t border-slate-800">
                      <div className="p-3 bg-blue-950/30 border border-blue-800/40 rounded-xl space-y-1">
                        <span className="text-blue-300 font-semibold text-[11px] flex items-center gap-1">
                          <Shield className="w-3.5 h-3.5" /> Security Activities
                        </span>
                        <ul className="text-slate-300 space-y-0.5 text-[11px] list-disc list-inside">
                          {p.security_activities?.map((s: string, i: number) => (
                            <li key={i}>{s}</li>
                          ))}
                        </ul>
                      </div>

                      <div className="p-3 bg-purple-950/30 border border-purple-800/40 rounded-xl space-y-1">
                        <span className="text-purple-300 font-semibold text-[11px] flex items-center gap-1">
                          <CheckCircle2 className="w-3.5 h-3.5" /> Testing & Verification Activities
                        </span>
                        <ul className="text-slate-300 space-y-0.5 text-[11px] list-disc list-inside">
                          {p.testing_activities?.map((t: string, i: number) => (
                            <li key={i}>{t}</li>
                          ))}
                        </ul>
                      </div>
                    </div>

                    {/* Criteria & Gates */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-3 border-t border-slate-800 text-[11px]">
                      <div>
                        <span className="text-slate-400 block font-semibold">Entry Criteria:</span>
                        <p className="text-slate-300 mt-0.5">{p.entry_criteria}</p>
                      </div>
                      <div>
                        <span className="text-slate-400 block font-semibold">Exit Criteria:</span>
                        <p className="text-slate-300 mt-0.5">{p.exit_criteria}</p>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
