import React from 'react';
import { ShieldAlert, ShieldCheck, AlertTriangle } from 'lucide-react';

interface ConfidenceProps {
  confidence: {
    overall_confidence: number;
    evidence_coverage: number;
    retrieval_relevance: number;
    contradiction_score?: number;
    is_sufficient_evidence: boolean;
    confidence_level: string;
  };
}

export const ConfidenceMeter: React.FC<ConfidenceProps> = ({ confidence }) => {
  const pct = Math.round(confidence.overall_confidence * 100);

  let color = "text-emerald-400 border-emerald-500/30 bg-emerald-950/20";
  let barColor = "bg-emerald-500";
  let Icon = ShieldCheck;

  if (confidence.confidence_level === "Low" || confidence.confidence_level === "Insufficient") {
    color = "text-rose-400 border-rose-500/30 bg-rose-950/20";
    barColor = "bg-rose-500";
    Icon = ShieldAlert;
  } else if (confidence.confidence_level === "Moderate") {
    color = "text-amber-400 border-amber-500/30 bg-amber-950/20";
    barColor = "bg-amber-500";
    Icon = AlertTriangle;
  }

  return (
    <div className={`p-3 rounded-lg border ${color} text-xs space-y-2`}>
      <div className="flex items-center justify-between font-semibold">
        <span className="flex items-center gap-1.5">
          <Icon className="w-4 h-4" />
          Evidence Grounding & Confidence: {confidence.confidence_level} ({pct}%)
        </span>
        <span className="text-[10px] px-2 py-0.5 rounded bg-slate-900 border border-slate-700 text-slate-300">
          Deterministic Metric
        </span>
      </div>

      {/* Progress Bar */}
      <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
        <div
          className={`h-full ${barColor} transition-all duration-500`}
          style={{ width: `${pct}%` }}
        />
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-3 gap-2 text-[11px] text-slate-400 pt-1">
        <div>
          Relevance: <span className="text-slate-200 font-mono">{Math.round(confidence.retrieval_relevance * 100)}%</span>
        </div>
        <div>
          Coverage: <span className="text-slate-200 font-mono">{Math.round(confidence.evidence_coverage * 100)}%</span>
        </div>
        <div>
          Evidence Sufficiency: <span className={confidence.is_sufficient_evidence ? "text-emerald-300" : "text-amber-300"}>
            {confidence.is_sufficient_evidence ? "Verified" : "Limited"}
          </span>
        </div>
      </div>

      {!confidence.is_sufficient_evidence && (
        <div className="text-[11px] text-amber-300 bg-amber-950/40 p-2 rounded border border-amber-800/50 mt-1 flex items-start gap-1.5">
          <AlertTriangle className="w-3.5 h-3.5 shrink-0 mt-0.5" />
          <span>
            <strong>Insufficient Grounded Evidence Notice:</strong> The local knowledge base contains limited direct precedent for this specific prompt. Recommendations are derived from general healthcare principles and require human clinical verification.
          </span>
        </div>
      )}
    </div>
  );
};
