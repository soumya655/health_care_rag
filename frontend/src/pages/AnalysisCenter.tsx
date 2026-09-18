import React, { useState } from 'react';
import {
  ShieldAlert, CheckCircle2, AlertTriangle, Search,
  ArrowRight, RefreshCw, HelpCircle, FileCheck2, GitCompare
} from 'lucide-react';
import { analyzeQuality, analyzeConflicts } from '../services/api';
import { CitationBadge } from '../components/CitationBadge';

export const AnalysisCenter: React.FC = () => {
  const [statement, setStatement] = useState(
    "Doctors shall quickly view patient records and update prescriptions periodically without unnecessary delays."
  );
  const [qualityResult, setQualityResult] = useState<any>(null);
  const [conflictResult, setConflictResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleAnalyze = async () => {
    if (!statement.trim() || loading) return;
    setLoading(true);
    try {
      const [qRes, cRes] = await Promise.all([
        analyzeQuality(statement),
        analyzeConflicts(statement)
      ]);
      setQualityResult(qRes);
      setConflictResult(cRes);
    } catch (e: any) {
      alert(`Analysis error: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
          <ShieldAlert className="w-5 h-5 text-cyan-400" />
          Requirements Quality & Conflict Analysis Center
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Automated ISO/IEC/IEEE 29148 quality assessment: detect linguistic ambiguity, untestable adjectives, missing actors, and cross-requirement contradictions.
        </p>
      </div>

      {/* Input Analysis Box */}
      <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-3">
        <label className="text-xs font-semibold text-slate-300 block">
          Requirement Statement to Audit:
        </label>
        <textarea
          value={statement}
          onChange={(e) => setStatement(e.target.value)}
          rows={3}
          placeholder="Enter a requirement statement (e.g. 'The system shall quickly display lab results to nurses')..."
          className="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-slate-100 font-mono focus:outline-none focus:border-cyan-500"
        />

        <div className="flex items-center justify-between pt-1">
          <span className="text-[11px] text-slate-400">
            Checks: Ambiguity • Incompleteness • Testability • Duplication • Conflict Detection
          </span>
          <button
            onClick={handleAnalyze}
            disabled={!statement.trim() || loading}
            className="px-5 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-semibold flex items-center gap-2 shadow-md cursor-pointer transition-all disabled:bg-slate-800"
          >
            {loading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <FileCheck2 className="w-3.5 h-3.5" />}
            <span>{loading ? 'Evaluating Quality...' : 'Run ISO 29148 Audit'}</span>
          </button>
        </div>
      </div>

      {/* Results Grid */}
      {qualityResult && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Quality & Ambiguity Card */}
          <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="font-bold text-sm text-slate-100 flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                Quality & Linguistic Precision Assessment
              </h3>
              <div className="flex items-center gap-2">
                <span className="text-xs font-mono font-bold text-cyan-300 bg-cyan-950 px-2 py-0.5 rounded border border-cyan-800">
                  Score: {Math.round(qualityResult.quality_score * 100)}%
                </span>
                <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                  Testability: <strong>{qualityResult.testability}</strong>
                </span>
              </div>
            </div>

            {/* Quality Warnings */}
            {qualityResult.quality_warnings && qualityResult.quality_warnings.length > 0 ? (
              <div className="space-y-2">
                <h4 className="text-xs font-semibold text-amber-300 flex items-center gap-1.5">
                  <AlertTriangle className="w-3.5 h-3.5" />
                  Identified Defects & Ambiguities ({qualityResult.quality_warnings.length})
                </h4>
                <div className="space-y-1.5">
                  {qualityResult.quality_warnings.map((w: string, i: number) => (
                    <div key={i} className="p-2.5 rounded-lg bg-amber-950/30 border border-amber-800/50 text-xs text-slate-300">
                      • {w}
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="p-3 bg-emerald-950/30 border border-emerald-800/50 rounded-lg text-xs text-emerald-300">
                ✓ Zero linguistic defects or weak qualitative adjectives detected.
              </div>
            )}

            {/* Clarification Questions */}
            {qualityResult.clarification_questions && qualityResult.clarification_questions.length > 0 && (
              <div className="space-y-2 pt-2 border-t border-slate-800">
                <h4 className="text-xs font-semibold text-cyan-300 flex items-center gap-1.5">
                  <HelpCircle className="w-3.5 h-3.5" />
                  Targeted Clarification Questions
                </h4>
                <ul className="space-y-1 text-xs text-slate-300 list-disc list-inside bg-slate-950/60 p-3 rounded-xl border border-slate-800">
                  {qualityResult.clarification_questions.map((q: string, i: number) => (
                    <li key={i}>{q}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Suggested Correction */}
            {qualityResult.suggested_correction && (
              <div className="space-y-1.5 pt-2 border-t border-slate-800">
                <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                  Recommended Normalized Statement (ISO 29148 Standard):
                </span>
                <p className="p-3 bg-slate-950 rounded-xl border border-cyan-800/50 text-xs text-cyan-200 font-mono leading-relaxed">
                  {qualityResult.suggested_correction}
                </p>
              </div>
            )}
          </div>

          {/* Conflict & Duplication Card */}
          <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="font-bold text-sm text-slate-100 flex items-center gap-2">
                <GitCompare className="w-4 h-4 text-purple-400" />
                Cross-Requirement Conflict Detection
              </h3>
              <span className={`text-xs px-2.5 py-0.5 rounded font-medium border ${
                conflictResult?.has_conflict
                  ? 'bg-rose-950 text-rose-300 border-rose-800'
                  : 'bg-emerald-950 text-emerald-300 border-emerald-800'
              }`}>
                {conflictResult?.has_conflict ? 'Contradiction Detected' : 'No Conflicts'}
              </span>
            </div>

            {conflictResult?.conflicts && conflictResult.conflicts.length > 0 ? (
              <div className="space-y-3">
                {conflictResult.conflicts.map((c: any, i: number) => (
                  <div key={i} className="p-3.5 bg-rose-950/20 border border-rose-800/60 rounded-xl text-xs space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-rose-400 font-mono">{c.conflicting_req_id}</span>
                      <span className="text-[10px] px-2 py-0.5 rounded bg-slate-900 text-slate-300">
                        {c.conflict_type}
                      </span>
                    </div>
                    <p className="text-slate-300">{c.explanation}</p>
                    {c.suggested_resolution && (
                      <div className="text-[11px] text-emerald-300 bg-slate-950/60 p-2 rounded border border-slate-800">
                        <strong>Resolution:</strong> {c.suggested_resolution}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="p-8 text-center text-xs text-slate-400 space-y-2 bg-slate-950/40 rounded-xl border border-slate-800">
                <CheckCircle2 className="w-8 h-8 text-emerald-400 mx-auto" />
                <p>Requirement is consistent with existing baselines. No behavioral or timing conflicts detected.</p>
              </div>
            )}

            {/* Citations used for Quality Rules */}
            {qualityResult.citations && qualityResult.citations.length > 0 && (
              <div className="space-y-2 pt-2 border-t border-slate-800">
                <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                  Grounding Standards Referenced:
                </span>
                <div className="space-y-1.5">
                  {qualityResult.citations.map((cit: any, i: number) => (
                    <CitationBadge key={i} citation={cit} />
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
