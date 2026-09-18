import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  GitMerge, Sliders, ArrowRight, CheckCircle2,
  RefreshCw, Cpu, Workflow, BarChart3, HelpCircle
} from 'lucide-react';
import { recommendSDLC, getLatestSDLC } from '../services/api';

export const SDLCRecommendation: React.FC = () => {
  const navigate = useNavigate();
  const [factors, setFactors] = useState<any>({
    project_name: "Hospital Inpatient EHR & Telehealth Platform",
    regulatory_criticality: 5,
    patient_safety_implications: 5,
    security_risk: 5,
    formal_verification_need: 5,
    testing_rigor: 5,
    documentation_rigor: 5,
    failure_consequences: 5,
    requirement_stability: 2,
    need_continuous_delivery: 4,
    expected_change_frequency: 4,
    legacy_dependence: 3,
    project_complexity: 4,
    system_size: 4,
    stakeholder_availability: 3
  });

  const [recommendation, setRecommendation] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadDefault();
  }, []);

  const loadDefault = async () => {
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

  const handleRecalculate = async () => {
    setLoading(true);
    try {
      const res = await recommendSDLC(factors);
      setRecommendation(res);
    } catch (e: any) {
      alert(`SDLC scoring error: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  const updateFactor = (key: string, val: number) => {
    setFactors((prev: any) => ({ ...prev, [key]: val }));
  };

  const factorControls = [
    { key: "regulatory_criticality", label: "Regulatory Oversight (HIPAA/FDA)", desc: "1 = Low / 5 = FDA Class III / Strict HIPAA" },
    { key: "patient_safety_implications", label: "Patient Safety Implications", desc: "1 = Zero Harm / 5 = Life-Critical Clinical Decisions" },
    { key: "security_risk", label: "ePHI Volume & Security Exposure", desc: "1 = Public Non-PHI / 5 = Massive Longitudinal Records" },
    { key: "formal_verification_need", label: "Formal V-Model Verification Need", desc: "1 = Informal Testing / 5 = Signed Regulatory Traceability" },
    { key: "testing_rigor", label: "Testing Rigor Required", desc: "1 = Unit Tests / 5 = ISO 14971 Safety & Pen Testing" },
    { key: "failure_consequences", label: "Consequences of System Failure", desc: "1 = Minor Inconvenience / 5 = Fatal Injury & Legal Penalties" },
    { key: "need_continuous_delivery", label: "Continuous Delivery / CI-CD Need", desc: "1 = Annual Deployment / 5 = Continuous Cloud Delivery" },
    { key: "requirement_stability", label: "Requirement Stability (Frozen)", desc: "1 = Highly Volatile / 5 = Completely Fixed Specifications" },
  ];

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <GitMerge className="w-5 h-5 text-cyan-400" />
            Deterministic SDLC Decision Engine & MCDA Scorer
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Hybrid architecture: Multi-Criteria Decision Analysis (MCDA) calculates exact mathematical percentages across models, paired with local Qwen clinical explanation.
          </p>
        </div>

        <button
          onClick={() => navigate('/sdlc/workflow')}
          className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-semibold flex items-center gap-2 shadow-md cursor-pointer transition-all"
        >
          <Workflow className="w-4 h-4" />
          <span>View 8-Phase Healthcare Workflow</span>
        </button>
      </div>

      {/* Main Grid: Factor Sliders & Ranked Output */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Col: Interactive Factors (5 cols) */}
        <div className="lg:col-span-5 glass-panel p-6 rounded-2xl border border-slate-800 space-y-5">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h3 className="font-bold text-xs text-slate-200 uppercase tracking-wider flex items-center gap-2">
              <Sliders className="w-4 h-4 text-cyan-400" />
              Derived Healthcare Project Factors
            </h3>
            <button
              onClick={handleRecalculate}
              disabled={loading}
              className="text-[11px] px-2.5 py-1 rounded bg-cyan-600 hover:bg-cyan-500 text-white font-medium cursor-pointer"
            >
              Recalculate
            </button>
          </div>

          <div className="space-y-4">
            <div>
              <label className="text-[11px] font-semibold text-slate-400 block mb-1">Project Name</label>
              <input
                type="text"
                value={factors.project_name}
                onChange={(e) => updateFactor("project_name", e.target.value as any)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-cyan-500"
              />
            </div>

            {factorControls.map((f) => (
              <div key={f.key} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-medium text-slate-200">{f.label}</span>
                  <span className="font-mono font-bold text-cyan-400 bg-cyan-950 px-1.5 py-0.5 rounded border border-cyan-800">
                    {factors[f.key]}/5
                  </span>
                </div>
                <input
                  type="range"
                  min="1"
                  max="5"
                  value={factors[f.key]}
                  onChange={(e) => updateFactor(f.key, parseInt(e.target.value))}
                  className="w-full accent-cyan-400 cursor-pointer h-1.5 bg-slate-800 rounded-lg"
                />
                <span className="text-[10px] text-slate-500 block">{f.desc}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Right Col: Ranked Models & Explanation (7 cols) */}
        <div className="lg:col-span-7 space-y-6">
          {/* Top Recommendation Banner */}
          <div className="glass-panel p-6 rounded-2xl border border-cyan-500/50 bg-cyan-950/20 relative overflow-hidden">
            <div className="flex items-start justify-between">
              <div>
                <span className="text-[10px] font-semibold uppercase tracking-wider text-cyan-400 bg-cyan-950 px-2 py-0.5 rounded border border-cyan-800">
                  Recommended Model (Rank #1)
                </span>
                <h3 className="text-xl font-extrabold text-white mt-1.5">
                  {recommendation?.recommended_model || "DevSecOps + V-Model (Recommended Hybrid)"}
                </h3>
                <p className="text-xs text-slate-300 mt-2 leading-relaxed">
                  {recommendation?.deterministic_rationale}
                </p>
              </div>
            </div>
          </div>

          {/* Ranked MCDA Bar Chart */}
          <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
            <h3 className="font-bold text-xs text-slate-200 uppercase tracking-wider flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-cyan-400" />
              Mathematically Calculated Suitability Ranking
            </h3>

            <div className="space-y-3">
              {recommendation?.ranked_models?.map((m: any) => (
                <div key={m.model_name} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-slate-200 flex items-center gap-2">
                      <span className="w-4 h-4 rounded-full bg-slate-800 text-[10px] flex items-center justify-center font-bold text-cyan-400">
                        {m.rank}
                      </span>
                      {m.model_name}
                    </span>
                    <span className="font-mono font-bold text-cyan-300">{m.score}%</span>
                  </div>

                  {/* Progress bar */}
                  <div className="w-full bg-slate-800/80 h-2 rounded-full overflow-hidden">
                    <div
                      className={`h-full transition-all duration-500 ${
                        m.rank === 1 ? 'bg-gradient-to-r from-cyan-500 to-blue-500' : 'bg-slate-600'
                      }`}
                      style={{ width: `${m.score}%` }}
                    />
                  </div>

                  <span className="text-[10px] text-slate-400">{m.fit_assessment}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Qwen Detailed Rationale */}
          <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-3">
            <h3 className="font-bold text-xs text-slate-200 uppercase tracking-wider flex items-center gap-2">
              <Cpu className="w-4 h-4 text-cyan-400" />
              Local Qwen LLM Architectural Rationale
            </h3>
            <p className="text-xs text-slate-300 leading-relaxed bg-slate-950/80 p-4 rounded-xl border border-slate-800/80 whitespace-pre-wrap">
              {recommendation?.llm_explanation || recommendation?.rationale || "Rationale derived from multi-criteria decision analysis."}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
