import React, { useState } from 'react';
import {
  Lock, Shield, Key, EyeOff, AlertTriangle, CheckCircle2,
  FileText, RefreshCw, Cpu, Database, UserCheck
} from 'lucide-react';
import { analyzeSecurity, analyzePrivacy } from '../services/api';
import { CitationBadge } from '../components/CitationBadge';

export const SecurityPrivacy: React.FC = () => {
  const [statement, setStatement] = useState(
    "Attending physicians and resident doctors shall access electronic health records for active patients on their inpatient census, with emergency break-glass override logged to the compliance office."
  );
  const [securityData, setSecurityData] = useState<any>(null);
  const [privacyData, setPrivacyData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleAudit = async () => {
    if (!statement.trim() || loading) return;
    setLoading(true);
    try {
      const [sec, priv] = await Promise.all([
        analyzeSecurity(statement),
        analyzePrivacy(statement)
      ]);
      setSecurityData(sec);
      setPrivacyData(priv);
    } catch (e: any) {
      alert(`Security & Privacy analysis error: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  const securityPillars = [
    { title: "MFA Authentication", desc: "FIDO2 / WebAuthn hardware keys (AAL2). Prohibits SMS OTP for workforce.", icon: Key },
    { title: "Treatment Census RBAC", desc: "Restricts chart access to active clinical care team members via ABAC.", icon: UserCheck },
    { title: "Emergency Break-Glass", desc: "Unlocks immediate care chart; mandates clinical reason & escalates to CISO.", icon: AlertTriangle },
    { title: "FIPS 140-3 Encryption", desc: "AES-256 at rest; TLS 1.3 in transit with HSTS and strict forward secrecy.", icon: Lock },
    { title: "Immutable ATNA Audit", desc: "Logs User ID, Patient MRN, Action, Timestamp (UTC). Retained 6+ years.", icon: FileText },
    { title: "Automatic Session Lock", desc: "3-5 minute screen timeout on shared clinical nurse station terminals.", icon: EyeOff }
  ];

  const phiDirectIdentifiers = [
    "Names", "Geographic Subdivisions", "Dates (except year)", "Telephone Numbers",
    "Fax Numbers", "Email Addresses", "Social Security Numbers", "Medical Record Numbers (MRN)",
    "Health Plan Numbers", "Account Numbers", "Certificate Numbers", "Vehicle Identifiers",
    "Device Serial Numbers", "Web URLs", "IP Addresses", "Biometric Identifiers",
    "Full-Face Photos", "Any Unique Identifying Code"
  ];

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
          <Lock className="w-5 h-5 text-cyan-400" />
          Healthcare Security & Privacy Governance Center
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Rigorous technical safeguards conforming to HIPAA Security Rule 45 CFR § 164.312, HIPAA Privacy Rule § 164.502, and NIST SP 800-66 Rev. 2.
        </p>
      </div>

      {/* Security Architecture Pillars */}
      <div className="space-y-3">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          Mandatory Technical Security Safeguards
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {securityPillars.map((p, i) => {
            const Icon = p.icon;
            return (
              <div key={i} className="glass-card p-4 rounded-xl border border-slate-800 space-y-2">
                <div className="flex items-center gap-2">
                  <div className="p-1.5 rounded-lg bg-cyan-950/80 border border-cyan-800 text-cyan-400">
                    <Icon className="w-4 h-4" />
                  </div>
                  <h4 className="font-semibold text-xs text-slate-100">{p.title}</h4>
                </div>
                <p className="text-[11px] text-slate-400 leading-relaxed">{p.desc}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Interactive Audit Box */}
      <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-3">
        <label className="text-xs font-semibold text-slate-300 block">
          Requirement Statement to Audit for Security & Privacy Safeguards:
        </label>
        <textarea
          value={statement}
          onChange={(e) => setStatement(e.target.value)}
          rows={3}
          className="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-slate-100 font-mono focus:outline-none focus:border-cyan-500"
        />

        <div className="flex items-center justify-between pt-1">
          <span className="text-[11px] text-slate-400">
            Evaluates: RBAC • Break-Glass Emergency Access • PHI Sensitivity • Audit Logging
          </span>
          <button
            onClick={handleAudit}
            disabled={!statement.trim() || loading}
            className="px-5 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-semibold flex items-center gap-2 shadow-md cursor-pointer transition-all disabled:bg-slate-800"
          >
            {loading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Shield className="w-3.5 h-3.5" />}
            <span>{loading ? 'Evaluating Controls...' : 'Audit Security & Privacy'}</span>
          </button>
        </div>
      </div>

      {/* Audit Output Results */}
      {securityData && privacyData && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Security Findings */}
          <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="font-bold text-sm text-slate-100 flex items-center gap-2">
                <Lock className="w-4 h-4 text-blue-400" />
                Technical Security Controls
              </h3>
              {securityData.break_glass_applicable && (
                <span className="text-xs px-2.5 py-0.5 rounded-full bg-amber-950 text-amber-300 border border-amber-800 font-medium">
                  Break-Glass Override Required
                </span>
              )}
            </div>

            <div className="space-y-2">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                Required Security Controls ({securityData.security_controls?.length || 0}):
              </span>
              <div className="space-y-1.5">
                {securityData.security_controls?.map((ctrl: string, i: number) => (
                  <div key={i} className="p-2.5 rounded-lg bg-blue-950/20 border border-blue-800/40 text-xs text-slate-200 flex items-start gap-2">
                    <CheckCircle2 className="w-3.5 h-3.5 text-blue-400 shrink-0 mt-0.5" />
                    <span>{ctrl}</span>
                  </div>
                ))}
              </div>
            </div>

            {securityData.citations && (
              <div className="space-y-2 pt-2 border-t border-slate-800">
                <span className="text-[10px] text-slate-400 block font-semibold uppercase">Security Citations:</span>
                <div className="space-y-1.5">
                  {securityData.citations.map((c: any, i: number) => (
                    <CitationBadge key={i} citation={c} />
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Privacy Findings */}
          <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="font-bold text-sm text-slate-100 flex items-center gap-2">
                <Shield className="w-4 h-4 text-teal-400" />
                Privacy & Data Subject Protections
              </h3>
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-teal-950 text-teal-300 border border-teal-800 font-medium">
                PHI Sensitivity: {privacyData.phi_sensitivity_level}
              </span>
            </div>

            <div className="space-y-2">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                Required Privacy Safeguards ({privacyData.privacy_controls?.length || 0}):
              </span>
              <div className="space-y-1.5">
                {privacyData.privacy_controls?.map((ctrl: string, i: number) => (
                  <div key={i} className="p-2.5 rounded-lg bg-teal-950/20 border border-teal-800/40 text-xs text-slate-200 flex items-start gap-2">
                    <CheckCircle2 className="w-3.5 h-3.5 text-teal-400 shrink-0 mt-0.5" />
                    <span>{ctrl}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* 18 Direct Identifiers Reference Box */}
            <div className="p-4 bg-slate-950/80 rounded-xl border border-slate-800 space-y-2">
              <h4 className="text-xs font-semibold text-slate-300">
                HIPAA 18 Direct Identifiers Monitored (45 CFR § 164.514):
              </h4>
              <div className="flex flex-wrap gap-1 text-[10px]">
                {phiDirectIdentifiers.map((idName, i) => (
                  <span key={i} className="px-1.5 py-0.5 rounded bg-slate-900 border border-slate-800 text-slate-400">
                    {idName}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
