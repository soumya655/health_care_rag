import React, { useState, useEffect } from 'react';
import {
  Users, Send, Sparkles, CheckCircle2, AlertCircle, HelpCircle,
  Clock, Stethoscope, RefreshCw, ChevronRight
} from 'lucide-react';
import { startInterview, respondInterview, listInterviews, getInterview } from '../services/api';

export const StakeholderInterview: React.FC<{ currentRole: string }> = ({ currentRole }) => {
  const [interviews, setInterviews] = useState<any[]>([]);
  const [activeInterview, setActiveInterview] = useState<any>(null);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [newTitle, setNewTitle] = useState('EHR Access & Clinical Care Elicitation');
  const [clinicalDomain, setClinicalDomain] = useState('EHR & Clinical Workflow');
  const [showNewModal, setShowNewModal] = useState(false);

  useEffect(() => {
    loadInterviewList();
  }, []);

  const loadInterviewList = async () => {
    try {
      const data = await listInterviews();
      setInterviews(data);
      if (data.length > 0 && !activeInterview) {
        loadInterviewDetail(data[0].id);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const loadInterviewDetail = async (id: string) => {
    try {
      setLoading(true);
      const data = await getInterview(id);
      setActiveInterview(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleStartNew = async () => {
    try {
      setLoading(true);
      const res = await startInterview(
        currentRole,
        clinicalDomain,
        "Doctors should be able to access patient records."
      );
      setShowNewModal(false);
      await loadInterviewList();
      setActiveInterview(res);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSendResponse = async (text?: string) => {
    const msg = text || inputMessage;
    if (!msg.trim() || !activeInterview || loading) return;

    setInputMessage('');
    setLoading(true);
    try {
      const updated = await respondInterview(activeInterview.id, msg);
      setActiveInterview(updated);
      await loadInterviewList();
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const dimensions26 = [
    "users_and_roles", "healthcare_workflow", "authorization", "authentication",
    "clinical_rules", "exceptional_conditions", "privacy", "consent",
    "auditability", "data_retention", "security", "interoperability",
    "performance", "availability", "regulatory_constraints", "failure_consequences"
  ];

  // Calculate covered dimensions across all messages
  const coveredDimensions = new Set<string>();
  if (activeInterview?.messages) {
    activeInterview.messages.forEach((m: any) => {
      if (m.dimensions_explored) {
        m.dimensions_explored.forEach((d: string) => coveredDimensions.add(d.toLowerCase()));
      }
    });
  }

  return (
    <div className="flex h-[calc(100vh-3.5rem)] max-w-7xl mx-auto p-6 gap-6">
      {/* Sidebar: Interview Sessions */}
      <div className="w-80 glass-panel rounded-2xl border border-slate-800 flex flex-col overflow-hidden">
        <div className="p-4 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Users className="w-4 h-4 text-cyan-400" />
            <h3 className="text-xs font-bold text-slate-100 uppercase tracking-wider">Interview Sessions</h3>
          </div>
          <button
            onClick={() => setShowNewModal(true)}
            className="text-[11px] px-2.5 py-1 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-medium cursor-pointer transition-colors"
          >
            + New
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {interviews.map((intv) => (
            <div
              key={intv.id}
              onClick={() => loadInterviewDetail(intv.id)}
              className={`p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                activeInterview?.id === intv.id
                  ? 'bg-cyan-950/40 border-cyan-500/60 shadow-md'
                  : 'bg-slate-900/40 border-slate-800 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between mb-1">
                <span className="font-semibold text-slate-200 truncate">{intv.title}</span>
                <span className="text-[10px] font-mono text-cyan-400 bg-cyan-950 px-1.5 py-0.5 rounded">
                  {intv.stakeholder_role}
                </span>
              </div>
              <p className="text-[11px] text-slate-400 truncate">{intv.clinical_domain}</p>
              <div className="flex items-center justify-between text-[10px] text-slate-500 pt-2 border-t border-slate-800/80 mt-2">
                <span>{intv.messages?.length || 0} turns</span>
                <span>{new Date(intv.created_at).toLocaleDateString()}</span>
              </div>
            </div>
          ))}

          {interviews.length === 0 && (
            <div className="p-6 text-center text-xs text-slate-500 space-y-2">
              <p>No interview sessions started.</p>
              <button
                onClick={handleStartNew}
                className="px-3 py-1.5 rounded-lg bg-cyan-600 text-white text-xs font-medium cursor-pointer"
              >
                Start First Elicitation
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Main Panel: Adaptive Conversation & Probing Follow-Ups */}
      <div className="flex-1 flex flex-col glass-panel rounded-2xl border border-slate-800 overflow-hidden">
        {activeInterview ? (
          <>
            {/* Interview Header */}
            <div className="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-950/50">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-sm font-bold text-slate-100">{activeInterview.title}</h2>
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-800 font-medium">
                    Adaptive Elicitation Active
                  </span>
                </div>
                <p className="text-xs text-slate-400 mt-0.5">
                  Interviewing: <strong>{activeInterview.stakeholder_role}</strong> • Domain: {activeInterview.clinical_domain}
                </p>
              </div>

              {/* Progress: Explored Dimensions */}
              <div className="text-right">
                <span className="text-[10px] text-slate-400 block mb-1">
                  Healthcare Dimensions Covered: <strong>{coveredDimensions.size}/{dimensions26.length}</strong>
                </span>
                <div className="w-36 bg-slate-800 h-1.5 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-cyan-500 transition-all duration-300"
                    style={{ width: `${Math.round((coveredDimensions.size / dimensions26.length) * 100)}%` }}
                  />
                </div>
              </div>
            </div>

            {/* Conversation Flow */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {activeInterview.messages?.map((m: any, idx: number) => (
                <div
                  key={idx}
                  className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}
                >
                  <div
                    className={`max-w-2xl rounded-2xl p-3.5 text-xs leading-relaxed space-y-2.5 ${
                      m.role === 'user'
                        ? 'bg-cyan-600 text-white rounded-br-none shadow-md'
                        : 'bg-slate-900 border border-slate-800 text-slate-200 rounded-bl-none'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-3 text-[10px] opacity-70 pb-1 border-b border-white/10">
                      <span className="font-semibold uppercase tracking-wider">
                        {m.role === 'user' ? activeInterview.stakeholder_role : 'Adaptive Requirements Analyst'}
                      </span>
                      <span>{new Date(m.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                    </div>

                    <p className="whitespace-pre-wrap">{m.content}</p>

                    {/* Probing Questions Box */}
                    {m.suggested_follow_ups && m.suggested_follow_ups.length > 0 && (
                      <div className="mt-2 pt-2 border-t border-slate-800 text-[11px] space-y-1.5 bg-slate-950/40 p-2 rounded">
                        <span className="text-cyan-300 font-semibold flex items-center gap-1">
                          <HelpCircle className="w-3 h-3" /> Probing Clinical & Safety Questions:
                        </span>
                        <div className="space-y-1">
                          {m.suggested_follow_ups.map((q: string, i: number) => (
                            <button
                              key={i}
                              onClick={() => handleSendResponse(q)}
                              className="text-left w-full p-1.5 rounded bg-slate-800/80 hover:bg-slate-800 text-slate-300 hover:text-white border border-slate-700/60 transition-colors flex items-start gap-1 cursor-pointer text-[11px]"
                            >
                              <ChevronRight className="w-3 h-3 text-cyan-400 shrink-0 mt-0.5" />
                              <span>{q}</span>
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {loading && (
                <div className="flex items-center gap-2 text-xs text-cyan-400 p-3 bg-slate-900/60 rounded-xl max-w-xs border border-slate-800">
                  <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                  <span>Analyzing answer for ambiguities and missing controls...</span>
                </div>
              )}
            </div>

            {/* Input Box */}
            <div className="p-4 border-t border-slate-800 bg-slate-950 flex gap-2">
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSendResponse()}
                placeholder="Answer the question or provide clinical requirements context..."
                className="flex-1 bg-slate-900 border border-slate-700 rounded-xl px-4 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
              />
              <button
                onClick={() => handleSendResponse()}
                disabled={!inputMessage.trim() || loading}
                className="px-4 py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 disabled:bg-slate-800 text-white text-xs font-semibold flex items-center gap-1.5 cursor-pointer transition-all"
              >
                <span>Send</span>
                <Send className="w-3.5 h-3.5" />
              </button>
            </div>
          </>
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center text-slate-400 p-8 space-y-4">
            <Users className="w-12 h-12 text-slate-600" />
            <p className="text-sm">Select an interview session or start a new adaptive elicitation.</p>
            <button
              onClick={handleStartNew}
              className="px-4 py-2 rounded-xl bg-cyan-600 text-white text-xs font-semibold cursor-pointer"
            >
              Start New Interview
            </button>
          </div>
        )}
      </div>

      {/* New Interview Modal */}
      {showNewModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="glass-panel p-6 rounded-2xl border border-slate-700 max-w-md w-full space-y-4">
            <h3 className="font-bold text-sm text-white">Start New Adaptive Interview</h3>
            <div className="space-y-3 text-xs">
              <div>
                <label className="text-slate-400 block mb-1">Interview Title</label>
                <input
                  type="text"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2 text-white focus:outline-none focus:border-cyan-500"
                />
              </div>
              <div>
                <label className="text-slate-400 block mb-1">Clinical Domain</label>
                <select
                  value={clinicalDomain}
                  onChange={(e) => setClinicalDomain(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2 text-white focus:outline-none focus:border-cyan-500"
                >
                  <option value="EHR & Clinical Workflow">EHR & Clinical Workflow</option>
                  <option value="Patient Portal & Telehealth">Patient Portal & Telehealth</option>
                  <option value="Pharmacy & Medication Administration (BCMA)">Pharmacy & Medication Administration (BCMA)</option>
                  <option value="Laboratory Information System (LIS)">Laboratory Information System (LIS)</option>
                  <option value="Health Information Exchange (HIE)">Health Information Exchange (HIE)</option>
                  <option value="Hospital Revenue Cycle & Billing">Hospital Revenue Cycle & Billing</option>
                </select>
              </div>
            </div>

            <div className="flex justify-end gap-2 pt-3 border-t border-slate-800">
              <button
                onClick={() => setShowNewModal(false)}
                className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs cursor-pointer"
              >
                Cancel
              </button>
              <button
                onClick={handleStartNew}
                className="px-4 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold cursor-pointer"
              >
                Begin Elicitation
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
