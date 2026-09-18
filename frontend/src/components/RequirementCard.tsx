import React from 'react';
import { useNavigate } from 'react-router-dom';
import { CheckCircle, XCircle, ChevronRight, Shield, Lock, FileCheck } from 'lucide-react';

interface RequirementCardProps {
  requirement: {
    id: string;
    title: string;
    statement: string;
    category: string;
    categories?: string[];
    priority: string;
    confidence?: number;
    approval_status: string;
    security_controls?: string[];
    applicable_regulations?: string[];
  };
  onApprove?: (id: string) => void;
  onReject?: (id: string) => void;
}

export const RequirementCard: React.FC<RequirementCardProps> = ({
  requirement,
  onApprove,
  onReject
}) => {
  const navigate = useNavigate();

  const getPriorityBadge = (p: string) => {
    switch (p.toLowerCase()) {
      case 'critical':
        return 'bg-rose-950/80 text-rose-300 border-rose-800';
      case 'high':
        return 'bg-amber-950/80 text-amber-300 border-amber-800';
      default:
        return 'bg-blue-950/80 text-blue-300 border-blue-800';
    }
  };

  const getStatusBadge = (s: string) => {
    switch (s.toLowerCase()) {
      case 'approved':
        return 'bg-emerald-950/80 text-emerald-300 border-emerald-800';
      case 'needs clarification':
        return 'bg-amber-950/80 text-amber-300 border-amber-800';
      case 'rejected':
        return 'bg-rose-950/80 text-rose-300 border-rose-800';
      default:
        return 'bg-slate-800 text-slate-300 border-slate-700';
    }
  };

  return (
    <div className="glass-card rounded-xl p-4 transition-all hover:translate-y-[-1px] space-y-3">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-2">
          <span className="font-mono text-xs font-bold text-cyan-400 bg-cyan-950/60 px-2 py-0.5 rounded border border-cyan-800">
            {requirement.id}
          </span>
          <h3 className="font-semibold text-sm text-slate-100">{requirement.title}</h3>
        </div>

        <div className="flex items-center gap-1.5 shrink-0">
          <span className={`text-[10px] px-2 py-0.5 rounded border font-medium ${getPriorityBadge(requirement.priority)}`}>
            {requirement.priority}
          </span>
          <span className={`text-[10px] px-2 py-0.5 rounded border font-medium ${getStatusBadge(requirement.approval_status)}`}>
            {requirement.approval_status}
          </span>
        </div>
      </div>

      {/* Normative Statement */}
      <p className="text-xs text-slate-300 leading-relaxed font-mono bg-slate-950/60 p-2.5 rounded-lg border border-slate-800/80">
        {requirement.statement}
      </p>

      {/* Tags and Meta */}
      <div className="flex flex-wrap items-center gap-1.5 text-[10px]">
        {(requirement.categories || [requirement.category]).map((c, i) => (
          <span key={i} className="px-2 py-0.5 rounded bg-slate-800/90 text-slate-300 border border-slate-700">
            {c}
          </span>
        ))}

        {requirement.security_controls && requirement.security_controls.length > 0 && (
          <span className="px-1.5 py-0.5 rounded bg-blue-950 text-blue-300 border border-blue-800 flex items-center gap-1">
            <Lock className="w-3 h-3" /> {requirement.security_controls.length} Security Controls
          </span>
        )}

        {requirement.applicable_regulations && requirement.applicable_regulations.length > 0 && (
          <span className="px-1.5 py-0.5 rounded bg-purple-950 text-purple-300 border border-purple-800 flex items-center gap-1">
            <Shield className="w-3 h-3" /> HIPAA / Reg
          </span>
        )}
      </div>

      {/* Actions */}
      <div className="flex items-center justify-between pt-2 border-t border-slate-800/80 text-xs">
        <button
          onClick={() => navigate(`/requirements/${requirement.id}`)}
          className="text-cyan-400 hover:text-cyan-300 flex items-center gap-1 font-medium cursor-pointer"
        >
          <span>View Full Traceability</span>
          <ChevronRight className="w-3.5 h-3.5" />
        </button>

        <div className="flex items-center gap-1.5">
          {onApprove && requirement.approval_status !== "Approved" && (
            <button
              onClick={() => onApprove(requirement.id)}
              className="px-2.5 py-1 rounded bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-800 text-[11px] font-medium flex items-center gap-1 cursor-pointer transition-colors"
            >
              <CheckCircle className="w-3 h-3" /> Approve
            </button>
          )}
          {onReject && requirement.approval_status !== "Rejected" && (
            <button
              onClick={() => onReject(requirement.id)}
              className="px-2.5 py-1 rounded bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 border border-rose-800 text-[11px] font-medium flex items-center gap-1 cursor-pointer transition-colors"
            >
              <XCircle className="w-3 h-3" /> Reject
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
