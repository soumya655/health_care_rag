import React, { useState } from 'react';
import {
  Scale, AlertTriangle, CheckCircle2, ShieldCheck,
  FileCheck, RefreshCw, BookOpen, ExternalLink
} from 'lucide-react';
import { analyzeCompliance } from '../services/api';
import { CitationBadge } from '../components/CitationBadge';

export const ComplianceCenter: React.FC = () => {
  const [statement, setStatement] = useState(
    "The electronic health record system shall expose an open RESTful API for patients to download all clinical progress notes, laboratory diagnostic reports, and medications."
  );
  const [complianceData, setComplianceData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleAudit = async () => {
    if (!statement.trim() || loading) return;
    setLoading(true);
    try {
      const res = await analyzeCompliance(statement);
      setComplianceData(res);
    } catch (e: any) {
      alert(`Compliance analysis error: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  const regulationsList = [
    {
      name: "HIPAA Security Rule",
      code: "45 CFR Parts 160/164",
      focus: "Administrative, Physical & Technical Safeguards for ePHI",
      badge: "Federal Law"
    },
    {
      name: "HIPAA Privacy Rule",
      code: "45 CFR Part 164 Subpart E",
      focus: "Individual Rights, Minimum Necessary, TPO Disclosures",
      badge: "Federal Law"
    },
    {
      name: "HITECH Act",
      code: "ARRA Title XIII",
      focus: "Mandatory Breach Notification (60-day rule), Business Associate Liability",
      badge: "Federal Law"
    },
    {
      name: "ONC 21st Century Cures Act",
      code: "45 CFR § 170.315(g)(10)",
      focus: "Information Blocking Prohibition & Standardized FHIR API Access",
      badge: "Federal Mandate"
    },
    {
      name: "FDA Software as a Medical Device (SaMD)",
      code: "21 CFR Part 820 / ISO 13485",
      focus: "Quality Management, Clinical Evaluation, Hazard Traceability",
      badge: "Safety Oversight"
    },
    {
      name: "42 CFR Part 2",
      code: "Substance Use Confidentiality",
      focus: "Strict Specific Patient Authorization for SUD Records",
      badge: "Specialized Privacy"
    }
  ];

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
          <Scale className="w-5 h-5 text-purple-400" />
          Healthcare Regulatory Compliance & Gap Analyzer
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Statutory regulation mapping, control gap detection, and audit checkpoints across HIPAA, HITECH, ONC Cures Act, and FDA SaMD.
        </p>
      </div>

      {/* Statutory Regulatory Frameworks */}
      <div className="space-y-3">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          Governing Healthcare Regulatory Frameworks
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {regulationsList.map((reg, idx) => (
            <div key={idx} className="glass-card p-4 rounded-xl border border-slate-800 space-y-2">
              <div className="flex items-center justify-between">
                <h4 className="font-semibold text-xs text-slate-100">{reg.name}</h4>
                <span className="text-[10px] px-1.5 py-0.5 rounded bg-purple-950 text-purple-300 border border-purple-800">
                  {reg.badge}
                </span>
              </div>
              <p className="font-mono text-[11px] text-cyan-400">{reg.code}</p>
              <p className="text-[11px] text-slate-400">{reg.focus}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Interactive Compliance Audit */}
      <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-3">
        <label className="text-xs font-semibold text-slate-300 block">
          Requirement Statement to Map Against Regulatory Frameworks:
        </label>
        <textarea
          value={statement}
          onChange={(e) => setStatement(e.target.value)}
          rows={3}
          className="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-slate-100 font-mono focus:outline-none focus:border-purple-500"
        />

        <div className="flex items-center justify-between pt-1">
          <span className="text-[11px] text-slate-400">
            Automates: Regulation Mapping • Gap Detection • Audit Checkpoints • Legal Disclaimer
          </span>
          <button
            onClick={handleAudit}
            disabled={!statement.trim() || loading}
            className="px-5 py-2 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white text-xs font-semibold flex items-center gap-2 shadow-md cursor-pointer transition-all disabled:bg-slate-800"
          >
            {loading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Scale className="w-3.5 h-3.5" />}
            <span>{loading ? 'Evaluating Compliance...' : 'Run Compliance Audit'}</span>
          </button>
        </div>
      </div>

      {/* Results View */}
      {complianceData && (
        <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-5">
          {/* Statutory Status & Mandatory Disclaimer */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 border-b border-slate-800 pb-4">
            <div>
              <span className="text-xs text-slate-400">Compliance Classification:</span>
              <div className="flex items-center gap-2 mt-1">
                <span className={`text-xs px-3 py-1 rounded-full font-bold border ${
                  complianceData.compliance_status === 'Compliant'
                    ? 'bg-emerald-950 text-emerald-300 border-emerald-800'
                    : 'bg-amber-950 text-amber-300 border-amber-800'
                }`}>
                  Status: {complianceData.compliance_status}
                </span>
                {complianceData.human_approval_required && (
                  <span className="text-xs px-2.5 py-0.5 rounded bg-rose-950 text-rose-300 border border-rose-800 font-semibold">
                    Human Regulatory Sign-off Required
                  </span>
                )}
              </div>
            </div>

            {/* Statutory Disclaimer */}
            <div className="p-3 rounded-xl bg-amber-950/30 border border-amber-800/60 text-[11px] text-amber-300 max-w-md flex items-start gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>{complianceData.legal_disclaimer}</span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Applicable Regulations */}
            <div className="space-y-3">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                <FileCheck className="w-4 h-4 text-purple-400" />
                Applicable Statutory Regulations ({complianceData.applicable_regulations?.length || 0})
              </h4>
              <div className="space-y-1.5">
                {complianceData.applicable_regulations?.map((reg: string, i: number) => (
                  <div key={i} className="p-3 rounded-xl bg-purple-950/20 border border-purple-800/50 text-xs text-slate-200 flex items-start gap-2">
                    <CheckCircle2 className="w-3.5 h-3.5 text-purple-400 shrink-0 mt-0.5" />
                    <span>{reg}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Audit Checkpoints & Gaps */}
            <div className="space-y-3">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-cyan-400" />
                Mandatory Auditor Verification Checkpoints
              </h4>
              <div className="space-y-2">
                {complianceData.audit_checkpoints?.map((chk: string, i: number) => (
                  <div key={i} className="p-3 rounded-xl bg-slate-900 border border-slate-800 text-xs text-slate-300 space-y-1">
                    <span className="font-mono text-cyan-400 text-[10px] block">AUDIT-CHECKPOINT-{i+1}</span>
                    <p>{chk}</p>
                  </div>
                ))}
              </div>

              {complianceData.compliance_gaps && complianceData.compliance_gaps.length > 0 && (
                <div className="pt-2">
                  <span className="text-[11px] font-semibold text-rose-400 uppercase tracking-wider block mb-1">
                    Identified Compliance Gaps:
                  </span>
                  <div className="p-3 bg-rose-950/20 border border-rose-800/60 rounded-xl text-xs text-slate-200">
                    {complianceData.compliance_gaps.map((g: string, i: number) => (
                      <div key={i}>• {g}</div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Citations */}
          {complianceData.citations && complianceData.citations.length > 0 && (
            <div className="pt-3 border-t border-slate-800 space-y-2">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                Regulatory Legal Sources Referenced:
              </span>
              <div className="space-y-1.5">
                {complianceData.citations.map((c: any, i: number) => (
                  <CitationBadge key={i} citation={c} />
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
