import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft, CheckCircle2, XCircle, Clock, Shield,
  Lock, Scale, AlertTriangle, GitCommit, FileText,
  Save, RefreshCw
} from 'lucide-react';
import { getRequirement, updateRequirement } from '../services/api';

export const RequirementDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [req, setReq] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [editStatement, setEditStatement] = useState('');
  const [editPriority, setEditPriority] = useState('Medium');
  const [editStatus, setEditStatus] = useState('Draft');

  useEffect(() => {
    if (id) loadRequirement(id);
  }, [id]);

  const loadRequirement = async (reqId: string) => {
    try {
      setLoading(true);
      const data = await getRequirement(reqId);
      setReq(data);
      setEditStatement(data.statement);
      setEditPriority(data.priority);
      setEditStatus(data.approval_status);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    if (!id) return;
    try {
      await updateRequirement(id, {
        statement: editStatement,
        priority: editPriority,
        approval_status: editStatus,
        change_summary: "Manual user edit via Requirement Detail view"
      });
      setEditing(false);
      await loadRequirement(id);
    } catch (e) {
      console.error(e);
    }
  };

  const handleStatusChange = async (newStatus: string) => {
    if (!id) return;
    try {
      await updateRequirement(id, {
        approval_status: newStatus,
        change_summary: `Status updated to ${newStatus}`
      });
      await loadRequirement(id);
    } catch (e) {
      console.error(e);
    }
  };

  if (loading) {
    return (
      <div className="p-12 text-center text-xs text-slate-500 flex items-center justify-center gap-2">
        <RefreshCw className="w-4 h-4 animate-spin text-cyan-400" />
        <span>Loading requirement traceability data...</span>
      </div>
    );
  }

  if (!req) {
    return (
      <div className="p-12 text-center text-xs text-slate-400 space-y-3">
        <p>Requirement not found.</p>
        <button onClick={() => navigate('/requirements')} className="text-cyan-400 underline">
          Back to Registry
        </button>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-5xl mx-auto space-y-6">
      {/* Back Button & Title Header */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => navigate('/requirements')}
          className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition-colors cursor-pointer"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Registry</span>
        </button>

        <div className="flex items-center gap-2">
          {editing ? (
            <button
              onClick={handleSave}
              className="px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold flex items-center gap-1.5 cursor-pointer shadow-md"
            >
              <Save className="w-3.5 h-3.5" /> Save Changes
            </button>
          ) : (
            <button
              onClick={() => setEditing(true)}
              className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium border border-slate-700 cursor-pointer"
            >
              Edit Requirement
            </button>
          )}

          {req.approval_status !== "Approved" && (
            <button
              onClick={() => handleStatusChange("Approved")}
              className="px-3 py-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-800 text-xs font-semibold flex items-center gap-1.5 cursor-pointer"
            >
              <CheckCircle2 className="w-3.5 h-3.5" /> Approve & Baseline
            </button>
          )}
        </div>
      </div>

      {/* Main Requirement Card */}
      <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className="font-mono text-sm font-bold text-cyan-400 bg-cyan-950 px-2.5 py-1 rounded border border-cyan-800">
              {req.id}
            </span>
            <h2 className="text-lg font-bold text-slate-100">{req.title}</h2>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs px-2.5 py-1 rounded bg-slate-800 text-slate-300 border border-slate-700">
              Priority: <strong>{req.priority}</strong>
            </span>
            <span className="text-xs px-2.5 py-1 rounded bg-cyan-950 text-cyan-300 border border-cyan-800">
              Status: <strong>{req.approval_status}</strong>
            </span>
          </div>
        </div>

        {/* Statement Box */}
        {editing ? (
          <div className="space-y-2">
            <label className="text-xs text-slate-400">Edit Normative Statement (RFC 2119):</label>
            <textarea
              value={editStatement}
              onChange={(e) => setEditStatement(e.target.value)}
              rows={3}
              className="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-slate-100 font-mono focus:outline-none focus:border-cyan-500"
            />
          </div>
        ) : (
          <div className="bg-slate-950/80 p-4 rounded-xl border border-slate-800/80 font-mono text-xs text-slate-200 leading-relaxed whitespace-pre-wrap">
            {req.statement}
          </div>
        )}

        {/* Metadata Details */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs pt-2 border-t border-slate-800 text-slate-400">
          <div>
            Primary Category: <strong className="text-slate-200 block">{req.category}</strong>
          </div>
          <div>
            Source Stakeholder: <strong className="text-slate-200 block">{req.source_stakeholder || 'Doctor'}</strong>
          </div>
          <div>
            Grounded Confidence: <strong className="text-emerald-400 block">{Math.round((req.confidence || 0.85) * 100)}%</strong>
          </div>
          <div>
            Created: <strong className="text-slate-200 block">{new Date(req.created_at).toLocaleDateString()}</strong>
          </div>
        </div>

        {/* Clinical / Business Justification */}
        {req.business_justification && (
          <div className="pt-2 text-xs">
            <span className="text-slate-400 block mb-1 font-medium">Clinical Rationale:</span>
            <p className="text-slate-300 bg-slate-900/60 p-2.5 rounded-lg border border-slate-800">
              {req.business_justification}
            </p>
          </div>
        )}

        {/* Acceptance Criteria */}
        {req.acceptance_criteria && req.acceptance_criteria.length > 0 && (
          <div className="pt-2 text-xs space-y-1.5">
            <span className="text-slate-400 block font-medium">Acceptance Criteria (Gherkin Syntax):</span>
            <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 font-mono text-[11px] text-emerald-300 space-y-1">
              {req.acceptance_criteria.map((ac: string, idx: number) => (
                <div key={idx}>• {ac}</div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Grid: Version History, Security, Compliance, Risks */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Version History Table */}
        <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-3">
          <h3 className="font-semibold text-xs text-slate-200 uppercase tracking-wider flex items-center gap-1.5">
            <GitCommit className="w-4 h-4 text-cyan-400" />
            Audit Version History ({req.versions?.length || 1})
          </h3>
          <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
            {req.versions?.map((v: any, idx: number) => (
              <div key={idx} className="p-2.5 bg-slate-900/60 rounded-lg border border-slate-800 text-xs space-y-1">
                <div className="flex items-center justify-between text-[11px]">
                  <span className="font-bold text-cyan-300">Version {v.version_number}</span>
                  <span className="text-slate-500">{new Date(v.timestamp).toLocaleString()}</span>
                </div>
                <p className="text-slate-300 text-[11px]">{v.changes_summary}</p>
                <span className="text-[10px] text-slate-500 block">Updated by: {v.updated_by}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Security & Regulatory Linkages */}
        <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-3">
          <h3 className="font-semibold text-xs text-slate-200 uppercase tracking-wider flex items-center gap-1.5">
            <Scale className="w-4 h-4 text-purple-400" />
            Security & Regulatory Controls
          </h3>

          <div className="space-y-2 text-xs">
            <div>
              <span className="text-[11px] text-slate-400 block mb-1">Security Controls:</span>
              <div className="flex flex-wrap gap-1.5">
                {(req.security_controls || ['RBAC Access Control', 'Audit Logging']).map((s: string, i: number) => (
                  <span key={i} className="px-2 py-0.5 rounded bg-blue-950 text-blue-300 border border-blue-800 text-[10px]">
                    {s}
                  </span>
                ))}
              </div>
            </div>

            <div className="pt-2">
              <span className="text-[11px] text-slate-400 block mb-1">Applicable Regulations:</span>
              <div className="flex flex-wrap gap-1.5">
                {(req.applicable_regulations || ['HIPAA 45 CFR § 164.312(a)(1)']).map((r: string, i: number) => (
                  <span key={i} className="px-2 py-0.5 rounded bg-purple-950 text-purple-300 border border-purple-800 text-[10px]">
                    {r}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
