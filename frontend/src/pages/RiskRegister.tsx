import React, { useState, useEffect } from 'react';
import {
  AlertTriangle, ShieldAlert, Plus, CheckCircle2,
  RefreshCw, Filter, Search, ArrowRight, ShieldCheck
} from 'lucide-react';
import { getRiskRegister, analyzeRisk } from '../services/api';

export const RiskRegister: React.FC = () => {
  const [risks, setRisks] = useState<any[]>([]);
  const [statement, setStatement] = useState('');
  const [loading, setLoading] = useState(true);
  const [evaluating, setEvaluating] = useState(false);
  const [filterCategory, setFilterCategory] = useState('All');

  useEffect(() => {
    loadRegister();
  }, []);

  const loadRegister = async () => {
    try {
      setLoading(true);
      const data = await getRiskRegister();
      setRisks(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleEvaluateNew = async () => {
    if (!statement.trim() || evaluating) return;
    try {
      setEvaluating(true);
      await analyzeRisk(statement);
      setStatement('');
      await loadRegister();
    } catch (e: any) {
      alert(`Error assessing risk: ${e.message}`);
    } finally {
      setEvaluating(false);
    }
  };

  const getSeverityBadge = (severity: number) => {
    if (severity >= 15) {
      return { label: `Critical (${severity})`, style: 'bg-rose-950 text-rose-300 border-rose-800' };
    } else if (severity >= 9) {
      return { label: `High (${severity})`, style: 'bg-amber-950 text-amber-300 border-amber-800' };
    } else if (severity >= 6) {
      return { label: `Medium (${severity})`, style: 'bg-yellow-950 text-yellow-300 border-yellow-800' };
    } else {
      return { label: `Low (${severity})`, style: 'bg-blue-950 text-blue-300 border-blue-800' };
    }
  };

  const filtered = risks.filter(r =>
    filterCategory === 'All' ? true : r.category === filterCategory
  );

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-rose-400" />
            Healthcare Clinical & Cybersecurity Risk Register
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            ISO 14971 / NIST SP 800-30 hazard analysis: 10 clinical and operational dimensions with mathematically calculated severity (Likelihood × Impact).
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs">
          <span className="text-slate-400">Filter Category:</span>
          <select
            value={filterCategory}
            onChange={(e) => setFilterCategory(e.target.value)}
            className="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-1.5 focus:outline-none focus:border-cyan-500"
          >
            <option value="All">All 10 Domains</option>
            <option value="Patient Safety">Patient Safety</option>
            <option value="Privacy">Privacy</option>
            <option value="Cybersecurity">Cybersecurity</option>
            <option value="Availability">Availability</option>
            <option value="Data Integrity">Data Integrity</option>
          </select>
        </div>
      </div>

      {/* Evaluate Requirement Risk Box */}
      <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-3">
        <label className="text-xs font-semibold text-slate-300 block">
          Assess Potential Hazards for Clinical Requirement:
        </label>
        <div className="flex gap-2">
          <input
            type="text"
            value={statement}
            onChange={(e) => setStatement(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleEvaluateNew()}
            placeholder="Describe clinical feature or operational change to perform hazard analysis..."
            className="flex-1 bg-slate-900 border border-slate-700 rounded-xl px-4 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
          />
          <button
            onClick={handleEvaluateNew}
            disabled={!statement.trim() || evaluating}
            className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-rose-600 to-amber-600 hover:from-rose-500 hover:to-amber-500 text-white text-xs font-semibold flex items-center gap-2 shadow-md cursor-pointer transition-all disabled:bg-slate-800"
          >
            {evaluating ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <ShieldAlert className="w-3.5 h-3.5" />}
            <span>{evaluating ? 'Analyzing...' : 'Assess Hazard'}</span>
          </button>
        </div>
      </div>

      {/* Risk Register Table */}
      <div className="glass-panel rounded-2xl border border-slate-800 overflow-hidden">
        <div className="p-4 border-b border-slate-800 flex items-center justify-between">
          <h3 className="font-bold text-xs text-slate-200 uppercase tracking-wider">
            Active Clinical & Architectural Risk Register ({filtered.length} Hazards)
          </h3>
          <span className="text-[11px] text-slate-400 font-mono">Formula: Severity = Likelihood (1-5) × Impact (1-5)</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-950/80 border-b border-slate-800 text-slate-400 text-[11px] uppercase tracking-wider">
                <th className="p-3 pl-4">Risk ID</th>
                <th className="p-3">Category</th>
                <th className="p-3">Hazard Description</th>
                <th className="p-3 text-center">Likelihood</th>
                <th className="p-3 text-center">Impact</th>
                <th className="p-3 text-center">Severity</th>
                <th className="p-3">Mitigation Strategy</th>
                <th className="p-3">Risk Owner</th>
                <th className="p-3 pr-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filtered.map((r) => {
                const sev = getSeverityBadge(r.severity);
                return (
                  <tr key={r.risk_id} className="hover:bg-slate-900/40 transition-colors">
                    <td className="p-3 pl-4 font-mono font-bold text-cyan-400">{r.risk_id}</td>
                    <td className="p-3">
                      <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 text-[10px] font-medium border border-slate-700">
                        {r.category}
                      </span>
                    </td>
                    <td className="p-3 max-w-xs text-slate-200 leading-relaxed">{r.description}</td>
                    <td className="p-3 text-center font-mono">{r.likelihood}/5</td>
                    <td className="p-3 text-center font-mono">{r.impact}/5</td>
                    <td className="p-3 text-center">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold border ${sev.style}`}>
                        {sev.label}
                      </span>
                    </td>
                    <td className="p-3 max-w-sm text-slate-300 leading-relaxed text-[11px]">{r.mitigation}</td>
                    <td className="p-3 text-slate-400 text-[11px]">{r.owner}</td>
                    <td className="p-3 pr-4">
                      <span className="px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 text-[10px]">
                        {r.status}
                      </span>
                    </td>
                  </tr>
                );
              })}

              {filtered.length === 0 && (
                <tr>
                  <td colSpan={9} className="p-8 text-center text-xs text-slate-500">
                    {loading ? 'Loading risks...' : 'No risk items recorded yet. Assess a requirement above.'}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
