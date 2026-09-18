import React, { useState, useEffect } from 'react';
import {
  CheckCircle2, XCircle, Edit3, RefreshCw, AlertCircle,
  ShieldCheck, ArrowRight, UserCheck, Check, X
} from 'lucide-react';
import {
  listApprovals, approveItem, rejectItem,
  modifyApprovalItem, regenerateApprovalItem
} from '../services/api';

export const ApprovalCenter: React.FC = () => {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedItem, setSelectedItem] = useState<any>(null);
  const [notes, setNotes] = useState('');
  const [editStatement, setEditStatement] = useState('');
  const [isEditing, setIsEditing] = useState(false);
  const [processingId, setProcessingId] = useState<string | null>(null);

  useEffect(() => {
    loadApprovals();
  }, []);

  const loadApprovals = async () => {
    try {
      setLoading(true);
      const data = await listApprovals();
      setItems(data);
      if (data.length > 0 && !selectedItem) {
        selectForReview(data[0]);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const selectForReview = (item: any) => {
    setSelectedItem(item);
    setEditStatement(item.statement);
    setIsEditing(false);
    setNotes('');
  };

  const handleApprove = async (id: string) => {
    setProcessingId(id);
    try {
      await approveItem(id, notes || "Formally approved by Chief Medical Informatics Officer");
      await loadApprovals();
    } catch (e: any) {
      alert(`Error approving: ${e.message}`);
    } finally {
      setProcessingId(null);
    }
  };

  const handleReject = async (id: string) => {
    if (!notes.trim()) {
      alert("Please provide review rejection notes explaining the clinical or safety deficiency.");
      return;
    }
    setProcessingId(id);
    try {
      await rejectItem(id, notes);
      await loadApprovals();
    } catch (e: any) {
      alert(`Error rejecting: ${e.message}`);
    } finally {
      setProcessingId(null);
    }
  };

  const handleModifyAndApprove = async (id: string) => {
    setProcessingId(id);
    try {
      await modifyApprovalItem(id, { statement: editStatement }, notes || "Modified by human reviewer");
      await loadApprovals();
    } catch (e: any) {
      alert(`Error: ${e.message}`);
    } finally {
      setProcessingId(null);
    }
  };

  const handleRegenerate = async (id: string) => {
    setProcessingId(id);
    try {
      await regenerateApprovalItem(id, notes || "Routed back for clarification and refinement");
      await loadApprovals();
    } catch (e: any) {
      alert(`Error: ${e.message}`);
    } finally {
      setProcessingId(null);
    }
  };

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
          <CheckCircle2 className="w-5 h-5 text-emerald-400" />
          Human-in-the-Loop Governance & Approval Center
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Authorized human oversight gate: Approve, Reject, Modify, or Request Regeneration for requirements, compliance interpretations, and high-risk safety controls.
        </p>
      </div>

      {/* Grid: Pending Review List & Review Workbench */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Col: Pending Items Queue (1 col) */}
        <div className="glass-panel p-4 rounded-2xl border border-slate-800 space-y-3">
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <h3 className="font-bold text-xs text-slate-200 uppercase tracking-wider">
              Pending Human Review Queue ({items.length})
            </h3>
            <button onClick={loadApprovals} className="text-slate-400 hover:text-white p-1">
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            </button>
          </div>

          <div className="space-y-2 max-h-[620px] overflow-y-auto pr-1">
            {items.map((item) => (
              <div
                key={item.id}
                onClick={() => selectForReview(item)}
                className={`p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                  selectedItem?.id === item.id
                    ? 'bg-cyan-950/40 border-cyan-500/60 shadow-md'
                    : 'bg-slate-900/50 border-slate-800 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="font-mono font-bold text-cyan-400">{item.entity_id}</span>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800">
                    {item.status}
                  </span>
                </div>
                <h4 className="font-semibold text-slate-200 truncate">{item.title}</h4>
                <p className="text-[11px] text-slate-400 line-clamp-2 mt-1">{item.statement}</p>
                <div className="flex items-center justify-between text-[10px] text-slate-500 pt-2 border-t border-slate-800/80 mt-2">
                  <span>Priority: {item.priority}</span>
                  <span>Confidence: {Math.round((item.confidence || 0.85) * 100)}%</span>
                </div>
              </div>
            ))}

            {items.length === 0 && (
              <div className="p-8 text-center text-xs text-slate-500 space-y-2">
                <CheckCircle2 className="w-8 h-8 text-emerald-400 mx-auto" />
                <p>Zero pending approvals! All extracted requirements and controls are baselined.</p>
              </div>
            )}
          </div>
        </div>

        {/* Right Col: Review & Adjudication Workbench (2 cols) */}
        <div className="lg:col-span-2 glass-panel p-6 rounded-2xl border border-slate-800 flex flex-col space-y-5 min-h-[600px]">
          {selectedItem ? (
            <>
              {/* Item Header */}
              <div className="flex items-start justify-between border-b border-slate-800 pb-3">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs font-bold text-cyan-400 bg-cyan-950 px-2 py-0.5 rounded border border-cyan-800">
                      {selectedItem.entity_id}
                    </span>
                    <h3 className="font-bold text-sm text-slate-100">{selectedItem.title}</h3>
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1">
                    Category: {selectedItem.category} • Priority: {selectedItem.priority} • Grounded Confidence: {Math.round((selectedItem.confidence || 0.85) * 100)}%
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setIsEditing(!isEditing)}
                    className="text-xs text-cyan-400 hover:text-cyan-300 flex items-center gap-1 font-medium cursor-pointer"
                  >
                    <Edit3 className="w-3.5 h-3.5" />
                    <span>{isEditing ? 'Cancel Edit' : 'Modify Statement'}</span>
                  </button>
                </div>
              </div>

              {/* Statement Viewer / Editor */}
              <div className="space-y-1.5 flex-1">
                <label className="text-xs font-semibold text-slate-300 block">
                  Requirement Statement Under Human Review:
                </label>
                {isEditing ? (
                  <textarea
                    value={editStatement}
                    onChange={(e) => setEditStatement(e.target.value)}
                    rows={5}
                    className="w-full bg-slate-900 border border-cyan-500/60 rounded-xl p-3 text-xs text-slate-100 font-mono focus:outline-none"
                  />
                ) : (
                  <div className="bg-slate-950/80 p-4 rounded-xl border border-slate-800 font-mono text-xs text-slate-200 leading-relaxed whitespace-pre-wrap">
                    {selectedItem.statement}
                  </div>
                )}
              </div>

              {/* Reviewer Notes Input */}
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-slate-300 block">
                  Clinical / Compliance Review Notes (Required for rejection or modification):
                </label>
                <input
                  type="text"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Enter justification rationale, regulatory reference, or clarification instructions..."
                  className="w-full bg-slate-900 border border-slate-700 rounded-xl px-4 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
                />
              </div>

              {/* Action Buttons Toolbar */}
              <div className="pt-3 border-t border-slate-800 flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleRegenerate(selectedItem.entity_id)}
                    disabled={processingId === selectedItem.entity_id}
                    className="px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 text-xs font-medium flex items-center gap-1.5 cursor-pointer"
                  >
                    <RefreshCw className="w-3.5 h-3.5" />
                    <span>Request Clarification</span>
                  </button>

                  <button
                    onClick={() => handleReject(selectedItem.entity_id)}
                    disabled={processingId === selectedItem.entity_id}
                    className="px-4 py-2 rounded-xl bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 border border-rose-800 text-xs font-semibold flex items-center gap-1.5 cursor-pointer"
                  >
                    <XCircle className="w-3.5 h-3.5" />
                    <span>Reject</span>
                  </button>
                </div>

                <div className="flex items-center gap-2">
                  {isEditing ? (
                    <button
                      onClick={() => handleModifyAndApprove(selectedItem.entity_id)}
                      disabled={processingId === selectedItem.entity_id}
                      className="px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 text-white text-xs font-semibold flex items-center gap-1.5 shadow-md cursor-pointer"
                    >
                      <Check className="w-3.5 h-3.5" />
                      <span>Save & Approve Baseline</span>
                    </button>
                  ) : (
                    <button
                      onClick={() => handleApprove(selectedItem.entity_id)}
                      disabled={processingId === selectedItem.entity_id}
                      className="px-5 py-2 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white text-xs font-semibold flex items-center gap-1.5 shadow-md cursor-pointer"
                    >
                      <CheckCircle2 className="w-4 h-4" />
                      <span>Approve & Baseline</span>
                    </button>
                  )}
                </div>
              </div>
            </>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-slate-500 space-y-2">
              <UserCheck className="w-10 h-10 text-slate-700" />
              <p className="text-xs">Select an item from the pending queue to inspect and adjudicate.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
