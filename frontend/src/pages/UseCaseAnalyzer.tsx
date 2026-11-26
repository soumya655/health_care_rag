import React, { useState, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles, Search, CheckCircle2, FileCode2, GitMerge, Shield, Lock,
  Scale, AlertTriangle, RefreshCw, Cpu, BookOpen, Edit3, Plus, Trash2,
  ArrowRight, ArrowLeft, Download, Copy, Check, Printer, ChevronDown, ChevronUp,
  Workflow, BarChart3, HelpCircle, CheckSquare, Square, ShieldCheck, FileText, Tag
} from 'lucide-react';
import { analyzeUseCase, proceedUseCase } from '../services/api';
import { ConfidenceMeter } from '../components/ConfidenceMeter';
import { CitationBadge } from '../components/CitationBadge';

interface UseCaseAnalyzerProps {
  currentRole: string;
}

type Step = 1 | 2 | 3 | 4;

const CATEGORIES = [
  'Functional',
  'Security',
  'Privacy',
  'Non-Functional',
  'Interface & Interoperability',
  'Regulatory & Compliance',
] as const;

const PREFIX_MAP: Record<string, string> = {
  'Functional': 'FR',
  'Security': 'SEC',
  'Privacy': 'PR',
  'Non-Functional': 'NFR',
  'Interface & Interoperability': 'IR',
  'Regulatory & Compliance': 'CR',
};

const EHR_REGRESSION_EXAMPLE = {
  label: 'EHR Full System (Example)',
  title: 'Secure Healthcare Electronic Health Record (EHR) Management System',
  text: `A hospital requires a secure Electronic Health Record (EHR) Management System that allows doctors and authorized healthcare professionals to access, create, update, and manage patient medical records.

Doctors should be able to register patients, view their medical history, record diagnoses, prescribe medications, request laboratory tests, and review laboratory results.

Nurses should be able to update vital signs, monitor patient status, and document medication administration.

Pharmacists should be able to review prescriptions and identify potential drug interactions before dispensing medications.

Patients should have access to a secure portal where they can view their medical history, prescriptions, laboratory reports, and upcoming appointments.

The system must implement role-based access control (RBAC), ensuring that users can only access information relevant to their responsibilities. All access to sensitive patient records must be logged with timestamps and user identification.

In emergency situations, authorized doctors should be able to use a break-glass override to access restricted patient information. Every emergency access must require justification and generate an audit event for subsequent review.

The system must protect patient information through encryption, secure authentication, session management, and access monitoring. Patient consent and privacy preferences must be respected when sharing medical information.

The system should also support audit trails, automatic session timeouts, data backup, and recovery mechanisms. It must maintain confidentiality, integrity, availability, usability, and compliance with applicable healthcare data protection requirements.`
};

export const UseCaseAnalyzer: React.FC<UseCaseAnalyzerProps> = ({ currentRole }) => {
  const navigate = useNavigate();

  // Step 1: Use Case Input
  const [step, setStep] = useState<Step>(1);
  const [projectTitle, setProjectTitle] = useState('');
  const [useCase, setUseCase] = useState('');
  const [analyzing, setAnalyzing] = useState(false);
  const [proceeding, setProceeding] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Step 2: Human Verification Workbench State
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [editableReqs, setEditableReqs] = useState<any[]>([]);
  const [editingIdx, setEditingIdx] = useState<number | null>(null);
  const [expandedEvidenceIdx, setExpandedEvidenceIdx] = useState<number | null>(null);
  const [categoryFilter, setCategoryFilter] = useState<string>('All');
  const [reviewerNotes, setReviewerNotes] = useState('');
  const [newManualCategory, setNewManualCategory] = useState<string>('Functional');

  // Step 3 & 4: IEEE SRS & SDLC Prediction
  const [proceedResult, setProceedResult] = useState<any>(null);
  const [copiedSrs, setCopiedSrs] = useState(false);
  const [expandedPhase, setExpandedPhase] = useState<number | null>(1);

  const sampleUseCases = [
    EHR_REGRESSION_EXAMPLE,
    {
      label: 'Short: Break-Glass Access',
      title: 'Emergency Break-Glass EHR Access',
      text: 'Doctors should only access patient records for patients under their active care, with emergency break-glass override requiring justification and generating an audit log.'
    },
    {
      label: 'Patient Portal & Lab Reporting',
      title: 'Patient Portal & Instant FHIR Lab Reporting',
      text: 'Build a patient portal where patients authenticate securely, view their laboratory diagnostic reports, manage consent preferences, and schedule follow-up appointments with primary care physicians.'
    },
    {
      label: 'Telehealth Licensing & Encryption',
      title: 'Multi-State Telehealth Consultation Platform',
      text: 'A telehealth platform shall verify physician state medical licensure matching the patient physical location before initiating encrypted video visits and sync encounter notes via HL7 FHIR.'
    }
  ];

  const handleAnalyzeUseCase = async () => {
    if (!useCase.trim() || analyzing) return;
    setError(null);
    setAnalyzing(true);
    try {
      const res = await analyzeUseCase({
        use_case: useCase.trim(),
        project_title: projectTitle.trim() || undefined,
        stakeholder_role: currentRole,
      });
      setAnalysisResult(res);
      setProjectTitle(res.project_title || projectTitle);
      setEditableReqs(
        (res.requirements || []).map((r: any) => ({
          ...r,
          included: true,
          verification_status: 'Pending', // Explicitly requires human verification!
          reviewer_notes: r.reviewer_notes || '',
        }))
      );
      setEditingIdx(null);
      setExpandedEvidenceIdx(null);
      setCategoryFilter('All');
      setStep(2);
    } catch (e: any) {
      setError(e.message || 'Failed to analyze use case. Ensure FastAPI and Ollama are running.');
    } finally {
      setAnalyzing(false);
    }
  };

  // Dynamic category counts across included requirements
  const categoryCounts = useMemo(() => {
    const counts: Record<string, number> = {};
    CATEGORIES.forEach((c) => { counts[c] = 0; });
    editableReqs.forEach((r) => {
      if (r.included !== false) {
        const cat = r.category || 'Functional';
        counts[cat] = (counts[cat] || 0) + 1;
      }
    });
    return counts;
  }, [editableReqs]);

  const includedCount = useMemo(
    () => editableReqs.filter((r) => r.included !== false).length,
    [editableReqs]
  );

  const verifiedCount = useMemo(
    () => editableReqs.filter((r) => r.included !== false && r.verification_status === 'Verified').length,
    [editableReqs]
  );

  const updateReq = (idx: number, patch: Record<string, any>) => {
    setEditableReqs((prev) => prev.map((r, i) => (i === idx ? { ...r, ...patch } : r)));
  };

  const toggleInclude = (idx: number) => {
    const current = editableReqs[idx];
    const nextInc = current.included === false;
    updateReq(idx, {
      included: nextInc,
      verification_status: nextInc ? (current.verification_status === 'Excluded' ? 'Pending' : current.verification_status) : 'Excluded',
    });
  };

  const toggleVerify = (idx: number) => {
    const current = editableReqs[idx];
    if (current.included === false) return;
    updateReq(idx, {
      verification_status: current.verification_status === 'Verified' ? 'Pending' : 'Verified',
    });
  };

  const verifyAllIncluded = () => {
    setEditableReqs((prev) =>
      prev.map((r) =>
        r.included !== false ? { ...r, verification_status: 'Verified' } : r
      )
    );
  };

  const addAcceptanceCriterion = (idx: number) => {
    const cur = editableReqs[idx];
    const list = [...(cur.acceptance_criteria || []), 'Given ..., When ..., Then the system SHALL ...'];
    updateReq(idx, { acceptance_criteria: list });
  };

  const updateAcceptanceCriterion = (reqIdx: number, acIdx: number, val: string) => {
    const cur = editableReqs[reqIdx];
    const list = [...(cur.acceptance_criteria || [])];
    list[acIdx] = val;
    updateReq(reqIdx, { acceptance_criteria: list });
  };

  const removeAcceptanceCriterion = (reqIdx: number, acIdx: number) => {
    const cur = editableReqs[reqIdx];
    const list = (cur.acceptance_criteria || []).filter((_: any, i: number) => i !== acIdx);
    updateReq(reqIdx, { acceptance_criteria: list });
  };

  const addManualRequirement = () => {
    const prefix = PREFIX_MAP[newManualCategory] || 'REQ';
    const existingSamePrefix = editableReqs.filter((r) => String(r.id).startsWith(`${prefix}-`)).length;
    const newId = `${prefix}-${String(existingSamePrefix + 1).padStart(3, '0')}`;
    const newReq = {
      id: newId,
      title: 'Manually Added Requirement',
      statement: 'The system SHALL ...',
      description: 'Manually authored requirement during stakeholder verification.',
      category: newManualCategory,
      categories: [newManualCategory],
      priority: 'High',
      source_stakeholder: currentRole,
      source_statement: 'Manually added by human reviewer',
      supporting_evidence: [],
      support_type: 'Manual Stakeholder Entry',
      evidence_confidence: 1.0,
      confidence: 1.0,
      confidence_level: 'High',
      verification_method: 'Test',
      acceptance_criteria: ['Given an authorized user, When performing the specified action, Then the system SHALL enforce the requirement.'],
      ambiguity_status: 'Clear',
      ambiguity_notes: [],
      included: true,
      verification_status: 'Pending',
      reviewer_notes: '',
    };
    setEditableReqs((prev) => [...prev, newReq]);
    setCategoryFilter('All');
    setEditingIdx(editableReqs.length);
  };

  const removeRequirement = (idx: number) => {
    setEditableReqs((prev) => prev.filter((_, i) => i !== idx));
    if (editingIdx === idx) setEditingIdx(null);
  };

  const handleProceed = async () => {
    const verifiedList = editableReqs.filter(
      (r) => r.included !== false && r.verification_status === 'Verified'
    );
    if (verifiedList.length === 0) {
      setError('Human verification required: please mark at least one included requirement as "Verified" before proceeding.');
      return;
    }
    setError(null);
    setProceeding(true);
    try {
      const res = await proceedUseCase({
        project_title: projectTitle.trim() || analysisResult?.project_title || 'System Specification',
        use_case: useCase.trim(),
        stakeholder_role: currentRole,
        verified_requirements: verifiedList,
        citations: analysisResult?.citations || [],
        risks: analysisResult?.risk_analysis?.identified_risks || [],
        reviewer_notes: reviewerNotes.trim() || undefined,
      });
      setProceedResult(res);
      setStep(3);
    } catch (e: any) {
      setError(e.message || 'Failed to generate IEEE SRS and SDLC Prediction.');
    } finally {
      setProceeding(false);
    }
  };

  const handleCopySrs = () => {
    const content = proceedResult?.srs_artifact?.content;
    if (!content) return;
    navigator.clipboard.writeText(content);
    setCopiedSrs(true);
    setTimeout(() => setCopiedSrs(false), 2000);
  };

  const handleDownloadSrs = () => {
    const content = proceedResult?.srs_artifact?.content;
    if (!content) return;
    const blob = new Blob([content], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    const safeName = (projectTitle || 'IEEE_SRS').replace(/[^a-z0-9]+/gi, '_').toLowerCase();
    a.download = `${safeName}_ieee_srs.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const visibleReqs = editableReqs
    .map((r, idx) => ({ r, idx }))
    .filter(({ r }) => categoryFilter === 'All' || r.category === categoryFilter);

  const stepsMeta = [
    { num: 1, title: '1. Enter Use Case', sub: 'Scenario input' },
    { num: 2, title: '2. Verify Requirements', sub: 'Atomic RAG review' },
    { num: 3, title: '3. IEEE SRS Document', sub: 'IEEE 830 / ISO 29148' },
    { num: 4, title: '4. SDLC Prediction', sub: 'MCDA & 8-phase workflow' },
  ];

  const canNavigateToStep = (target: Step) => {
    if (target === 1) return true;
    if (target === 2) return Boolean(analysisResult);
    if (target === 3 || target === 4) return Boolean(proceedResult);
    return false;
  };

  const getCategoryBadgeStyle = (cat: string) => {
    switch (cat) {
      case 'Functional': return 'bg-cyan-950/80 text-cyan-300 border-cyan-800';
      case 'Security': return 'bg-blue-950/80 text-blue-300 border-blue-800';
      case 'Privacy': return 'bg-teal-950/80 text-teal-300 border-teal-800';
      case 'Non-Functional': return 'bg-amber-950/80 text-amber-300 border-amber-800';
      case 'Interface & Interoperability': return 'bg-indigo-950/80 text-indigo-300 border-indigo-800';
      case 'Regulatory & Compliance': return 'bg-purple-950/80 text-purple-300 border-purple-800';
      default: return 'bg-slate-800 text-slate-300 border-slate-700';
    }
  };

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto space-y-6">
      {/* Top Engine Banner */}
      <div className="glass-panel p-5 rounded-2xl border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-cyan-950 text-cyan-300 border border-cyan-800 text-[11px] font-semibold mb-2">
            <Cpu className="w-3.5 h-3.5" />
            Local ChromaDB RAG (58 Docs) + Ollama <span className="font-mono text-white">qwen2.5:3b</span>
          </div>
          <h2 className="text-xl md:text-2xl font-bold text-slate-100 tracking-tight">
            Use Case Requirements Decomposer, IEEE SRS &amp; SDLC Predictor
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Decompose healthcare scenarios into atomic, verifiable requirements (FR, SEC, PR, NFR, IR, CR), verify with per-requirement RAG evidence, generate an IEEE 830 SRS, and predict the optimal SDLC.
          </p>
        </div>

        <span className="px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-slate-300 text-xs shrink-0">
          Role: <strong className="text-cyan-300">{currentRole}</strong>
        </span>
      </div>

      {/* 4-Step Progress Stepper */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        {stepsMeta.map((s) => {
          const isActive = step === s.num;
          const isDone =
            (s.num === 1 && Boolean(analysisResult)) ||
            (s.num === 2 && Boolean(proceedResult)) ||
            (s.num === 3 && Boolean(proceedResult) && step >= 3) ||
            (s.num === 4 && Boolean(proceedResult) && step === 4);
          const clickable = canNavigateToStep(s.num as Step);

          return (
            <button
              key={s.num}
              type="button"
              disabled={!clickable}
              onClick={() => clickable && setStep(s.num as Step)}
              className={`p-3.5 rounded-xl border text-left transition-all ${
                isActive
                  ? 'bg-cyan-950/50 border-cyan-500 shadow-lg shadow-cyan-950/40 cursor-pointer'
                  : clickable
                  ? 'bg-slate-900/70 border-slate-700 hover:border-cyan-600/60 cursor-pointer'
                  : 'bg-slate-900/30 border-slate-800/80 opacity-60 cursor-not-allowed'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className={`text-xs font-bold ${isActive ? 'text-cyan-300' : 'text-slate-200'}`}>
                  {s.title}
                </span>
                {isDone && <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />}
              </div>
              <span className="text-[11px] text-slate-400 block mt-0.5">{s.sub}</span>
            </button>
          );
        })}
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-950/50 border border-rose-700 text-xs text-rose-200 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* =================================================================== */}
      {/* STEP 1: USE CASE INPUT BOX                                          */}
      {/* =================================================================== */}
      {step === 1 && (
        <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-5">
          <div className="space-y-1">
            <h3 className="text-sm font-bold text-slate-100 flex items-center gap-2">
              <Search className="w-4 h-4 text-cyan-400" />
              Step 1: Enter Your Healthcare Use Case
            </h3>
            <p className="text-xs text-slate-400">
              Multi-paragraph scenarios are automatically decomposed into independent, atomic, testable requirements across Functional, Security, Privacy, Non-Functional, Interface, and Compliance categories.
            </p>
          </div>

          <div className="space-y-2">
            <label className="text-xs font-semibold text-slate-300 block">
              Project / System Title <span className="text-slate-500 font-normal">(optional)</span>
            </label>
            <input
              type="text"
              value={projectTitle}
              onChange={(e) => setProjectTitle(e.target.value)}
              placeholder="e.g., Secure Healthcare Electronic Health Record (EHR) Management System"
              className="w-full bg-slate-900/90 border border-slate-700 focus:border-cyan-500 rounded-xl px-4 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none"
            />
          </div>

          <div className="space-y-2">
            <label className="text-xs font-semibold text-slate-300 block">
              Use Case Scenario
            </label>
            <textarea
              value={useCase}
              onChange={(e) => setUseCase(e.target.value)}
              rows={9}
              placeholder="Describe actors, clinical workflows, security, privacy, audit, backup/recovery, and compliance needs..."
              className="w-full bg-slate-900/90 border border-slate-700 focus:border-cyan-500 rounded-2xl p-4 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-cyan-500 leading-relaxed"
            />
          </div>

          <div className="space-y-2">
            <span className="text-[11px] font-medium text-slate-400 block">
              Load Example Use Case:
            </span>
            <div className="flex flex-wrap gap-2">
              {sampleUseCases.map((sample, i) => (
                <button
                  key={i}
                  type="button"
                  onClick={() => {
                    setProjectTitle(sample.title);
                    setUseCase(sample.text);
                  }}
                  className="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 hover:border-cyan-700 text-[11px] transition-colors cursor-pointer"
                >
                  {sample.label}
                </button>
              ))}
            </div>
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-3 border-t border-slate-800">
            <div className="text-[11px] text-slate-400">
              Pipeline: Semantic Decomposition (Qwen2.5:3b) → Per-Req ChromaDB RAG → ISO 29148 Quality Check → Human Verification
            </div>
            <button
              type="button"
              onClick={handleAnalyzeUseCase}
              disabled={!useCase.trim() || analyzing}
              className={`px-6 py-3 rounded-xl text-xs font-bold flex items-center justify-center gap-2 shadow-lg transition-all cursor-pointer ${
                useCase.trim() && !analyzing
                  ? 'bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white shadow-cyan-950'
                  : 'bg-slate-800 text-slate-500 cursor-not-allowed border border-slate-700'
              }`}
            >
              {analyzing ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Decomposing &amp; Grounding with RAG + Qwen2.5:3b...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  <span>Analyze for Requirements</span>
                </>
              )}
            </button>
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* STEP 2: HUMAN VERIFICATION INTERFACE                                */}
      {/* =================================================================== */}
      {step === 2 && analysisResult && (
        <div className="space-y-5">
          {/* Verification Header & Proceed Gate */}
          <div className="glass-panel p-5 rounded-2xl border border-amber-500/40 bg-amber-950/10 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800">
                  Human Verification Required
                </span>
                <span className="text-xs font-mono text-slate-300">
                  Verified: <strong className="text-emerald-400">{verifiedCount}</strong> / {includedCount} included
                </span>
              </div>
              <h3 className="text-base font-bold text-slate-100 mt-1.5">
                {projectTitle || analysisResult.project_title}
              </h3>
              <p className="text-xs text-slate-300 mt-0.5">
                Inspect each atomic requirement, edit statements or acceptance criteria, review per-requirement RAG evidence, and explicitly mark items as <strong>Verified</strong> before generating the IEEE SRS.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={() => setStep(1)}
                className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 flex items-center gap-1.5 cursor-pointer"
              >
                <ArrowLeft className="w-3.5 h-3.5" />
                <span>Edit Use Case</span>
              </button>
              <button
                type="button"
                onClick={verifyAllIncluded}
                className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-emerald-950 text-emerald-300 border border-emerald-800 text-xs font-semibold flex items-center gap-1.5 cursor-pointer"
              >
                <ShieldCheck className="w-3.5 h-3.5" />
                <span>Mark All Included Verified</span>
              </button>
              <button
                type="button"
                onClick={handleProceed}
                disabled={proceeding || verifiedCount === 0}
                className={`px-5 py-2.5 rounded-xl text-xs font-bold flex items-center gap-2 shadow-lg transition-all cursor-pointer ${
                  verifiedCount > 0 && !proceeding
                    ? 'bg-gradient-to-r from-emerald-600 to-cyan-600 hover:from-emerald-500 hover:to-cyan-500 text-white'
                    : 'bg-slate-800 text-slate-500 border border-slate-700 cursor-not-allowed'
                }`}
              >
                {proceeding ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    <span>Generating IEEE SRS &amp; SDLC...</span>
                  </>
                ) : (
                  <>
                    <CheckCircle2 className="w-4 h-4" />
                    <span>Proceed ({verifiedCount} Verified) → IEEE SRS &amp; SDLC</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Category-wise Counts & Filter Bar */}
          <div className="glass-panel p-3.5 rounded-xl border border-slate-800 flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <button
                type="button"
                onClick={() => setCategoryFilter('All')}
                className={`px-3 py-1.5 rounded-lg border font-semibold cursor-pointer ${
                  categoryFilter === 'All'
                    ? 'bg-cyan-600 text-white border-cyan-500'
                    : 'bg-slate-900 text-slate-300 border-slate-700 hover:border-slate-600'
                }`}
              >
                All ({includedCount})
              </button>
              {CATEGORIES.map((cat) => (
                <button
                  key={cat}
                  type="button"
                  onClick={() => setCategoryFilter(cat)}
                  className={`px-2.5 py-1.5 rounded-lg border text-[11px] font-medium cursor-pointer transition-all ${
                    categoryFilter === cat
                      ? 'bg-cyan-950 text-cyan-300 border-cyan-500'
                      : 'bg-slate-900/70 text-slate-300 border-slate-800 hover:border-slate-700'
                  }`}
                >
                  {cat}: <strong className="text-white">{categoryCounts[cat] || 0}</strong>
                </button>
              ))}
            </div>

            {/* Add Manual Requirement */}
            <div className="flex items-center gap-2">
              <select
                value={newManualCategory}
                onChange={(e) => setNewManualCategory(e.target.value)}
                className="bg-slate-900 border border-slate-700 text-xs text-slate-200 rounded-lg px-2.5 py-1.5"
              >
                {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <button
                type="button"
                onClick={addManualRequirement}
                className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-slate-700 text-xs font-medium flex items-center gap-1.5 cursor-pointer"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Add Requirement</span>
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Left 8 cols: Individual Reviewable Requirements */}
            <div className="lg:col-span-8 space-y-3">
              {visibleReqs.map(({ r: req, idx }) => {
                const isEditing = editingIdx === idx;
                const isExcluded = req.included === false;
                const isVerified = !isExcluded && req.verification_status === 'Verified';
                const showEvidence = expandedEvidenceIdx === idx;

                return (
                  <div
                    key={`${req.id}-${idx}`}
                    className={`glass-card p-4 rounded-xl border transition-all space-y-3 ${
                      isExcluded
                        ? 'border-slate-800/60 bg-slate-950/40 opacity-55'
                        : isVerified
                        ? 'border-emerald-500/50 bg-slate-900/85'
                        : 'border-slate-700/80 bg-slate-900/75'
                    }`}
                  >
                    {/* Top Row: Include checkbox, ID, Title, Badges, Verify & Edit buttons */}
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div className="flex items-start gap-2.5 flex-1 min-w-[240px]">
                        <button
                          type="button"
                          onClick={() => toggleInclude(idx)}
                          className="mt-0.5 text-cyan-400 hover:text-cyan-300 cursor-pointer"
                          title={isExcluded ? 'Excluded from SRS (click to include)' : 'Included in SRS (click to exclude)'}
                        >
                          {!isExcluded ? <CheckSquare className="w-4 h-4" /> : <Square className="w-4 h-4 text-slate-500" />}
                        </button>

                        <div className="flex-1 space-y-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="font-mono text-xs font-bold text-cyan-300 bg-cyan-950 px-2 py-0.5 rounded border border-cyan-800">
                              {req.id}
                            </span>
                            {isEditing ? (
                              <input
                                type="text"
                                value={req.title}
                                onChange={(e) => updateReq(idx, { title: e.target.value })}
                                className="flex-1 bg-slate-950 border border-cyan-600 rounded px-2 py-1 text-xs text-white focus:outline-none"
                              />
                            ) : (
                              <span className="font-semibold text-sm text-slate-100">{req.title}</span>
                            )}
                          </div>
                        </div>
                      </div>

                      <div className="flex flex-wrap items-center gap-1.5 shrink-0">
                        <span className={`text-[10px] px-2 py-0.5 rounded border font-medium ${getCategoryBadgeStyle(req.category)}`}>
                          {req.category}
                        </span>

                        <select
                          value={req.priority}
                          onChange={(e) => updateReq(idx, { priority: e.target.value })}
                          className="bg-slate-950 border border-slate-700 text-[10px] text-amber-300 rounded px-1.5 py-0.5 font-semibold cursor-pointer"
                          title="Priority"
                        >
                          <option value="Critical">Critical</option>
                          <option value="High">High</option>
                          <option value="Medium">Medium</option>
                          <option value="Low">Low</option>
                        </select>

                        {!isExcluded && (
                          <button
                            type="button"
                            onClick={() => toggleVerify(idx)}
                            className={`px-2.5 py-0.5 rounded text-[11px] font-semibold border flex items-center gap-1 cursor-pointer transition-colors ${
                              isVerified
                                ? 'bg-emerald-950 text-emerald-300 border-emerald-600'
                                : 'bg-amber-950/60 hover:bg-emerald-950/60 text-amber-300 hover:text-emerald-300 border-amber-700'
                            }`}
                          >
                            <CheckCircle2 className="w-3 h-3" />
                            <span>{isVerified ? 'Verified' : 'Verify'}</span>
                          </button>
                        )}

                        <button
                          type="button"
                          onClick={() => setEditingIdx(isEditing ? null : idx)}
                          className="p-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 cursor-pointer"
                          title="Edit requirement & acceptance criteria"
                        >
                          {isEditing ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Edit3 className="w-3.5 h-3.5" />}
                        </button>
                        <button
                          type="button"
                          onClick={() => removeRequirement(idx)}
                          className="p-1 rounded bg-slate-800 hover:bg-rose-950 text-slate-400 hover:text-rose-400 cursor-pointer"
                          title="Delete requirement"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>

                    {/* Normative Statement */}
                    {isEditing ? (
                      <div className="space-y-2">
                        <textarea
                          value={req.statement}
                          onChange={(e) => updateReq(idx, { statement: e.target.value })}
                          rows={2}
                          className="w-full bg-slate-950 border border-cyan-600 rounded-lg p-2.5 text-xs text-slate-100 font-mono focus:outline-none"
                        />
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs">
                          <div>
                            <span className="text-[10px] text-slate-400 block mb-0.5">Category</span>
                            <select
                              value={req.category}
                              onChange={(e) => updateReq(idx, { category: e.target.value, categories: [e.target.value] })}
                              className="w-full bg-slate-950 border border-slate-700 rounded px-2 py-1 text-xs text-slate-200"
                            >
                              {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
                            </select>
                          </div>
                          <div>
                            <span className="text-[10px] text-slate-400 block mb-0.5">Stakeholder / Actor</span>
                            <input
                              type="text"
                              value={req.source_stakeholder || ''}
                              onChange={(e) => updateReq(idx, { source_stakeholder: e.target.value })}
                              className="w-full bg-slate-950 border border-slate-700 rounded px-2 py-1 text-xs text-slate-200"
                            />
                          </div>
                          <div>
                            <span className="text-[10px] text-slate-400 block mb-0.5">Verification Method</span>
                            <select
                              value={req.verification_method || 'Test'}
                              onChange={(e) => updateReq(idx, { verification_method: e.target.value })}
                              className="w-full bg-slate-950 border border-slate-700 rounded px-2 py-1 text-xs text-slate-200"
                            >
                              <option value="Test">Test</option>
                              <option value="Inspection">Inspection</option>
                              <option value="Demonstration">Demonstration</option>
                              <option value="Analysis">Analysis</option>
                            </select>
                          </div>
                        </div>
                      </div>
                    ) : (
                      <p className="text-xs text-slate-200 font-mono bg-slate-950/75 p-3 rounded-lg border border-slate-800/80 leading-relaxed">
                        {req.statement}
                      </p>
                    )}

                    {/* Metadata & Quality Strip */}
                    <div className="flex flex-wrap items-center gap-2 text-[10px]">
                      <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                        Actor: <strong className="text-slate-100">{req.source_stakeholder || currentRole}</strong>
                      </span>
                      <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                        Verify via: <strong className="text-slate-100">{req.verification_method || 'Test'}</strong>
                      </span>
                      <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                        Grounding: <strong className="text-cyan-300">{req.support_type || 'Direct'}</strong> ({Math.round((req.evidence_confidence || req.confidence || 0.8) * 100)}%)
                      </span>
                      <span className={`px-2 py-0.5 rounded border ${
                        req.ambiguity_status === 'Clear'
                          ? 'bg-emerald-950/60 text-emerald-300 border-emerald-800'
                          : 'bg-amber-950/60 text-amber-300 border-amber-800'
                      }`}>
                        {req.ambiguity_status || 'Clear'}
                      </span>
                      <button
                        type="button"
                        onClick={() => setExpandedEvidenceIdx(showEvidence ? null : idx)}
                        className="ml-auto text-cyan-400 hover:text-cyan-300 flex items-center gap-1 font-medium cursor-pointer"
                      >
                        <BookOpen className="w-3 h-3" />
                        <span>Evidence &amp; Source ({req.supporting_evidence?.length || 0})</span>
                        {showEvidence ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                      </button>
                    </div>

                    {/* Ambiguity / Missing Parameter Flags */}
                    {req.ambiguity_notes && req.ambiguity_notes.length > 0 && (
                      <div className="text-[11px] text-amber-200 bg-amber-950/25 border border-amber-800/50 rounded-lg p-2 space-y-0.5">
                        {req.ambiguity_notes.map((n: string, nIdx: number) => (
                          <div key={nIdx}>⚠ {n}</div>
                        ))}
                      </div>
                    )}

                    {/* Acceptance Criteria (View & Inline Add/Edit) */}
                    <div className="bg-emerald-950/15 border border-emerald-900/40 rounded-lg p-2.5 space-y-1.5">
                      <div className="flex items-center justify-between">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-300">
                          Acceptance Criteria ({req.acceptance_criteria?.length || 0})
                        </span>
                        {isEditing && (
                          <button
                            type="button"
                            onClick={() => addAcceptanceCriterion(idx)}
                            className="text-[10px] text-cyan-300 hover:text-cyan-200 flex items-center gap-1 cursor-pointer"
                          >
                            <Plus className="w-3 h-3" /> Add Scenario
                          </button>
                        )}
                      </div>

                      {(req.acceptance_criteria || []).map((ac: string, acIdx: number) =>
                        isEditing ? (
                          <div key={acIdx} className="flex items-start gap-1.5">
                            <textarea
                              value={ac}
                              onChange={(e) => updateAcceptanceCriterion(idx, acIdx, e.target.value)}
                              rows={2}
                              className="flex-1 bg-slate-950 border border-slate-700 rounded p-1.5 text-[11px] font-mono text-emerald-200"
                            />
                            <button
                              type="button"
                              onClick={() => removeAcceptanceCriterion(idx, acIdx)}
                              className="p-1 text-rose-400 hover:text-rose-300 cursor-pointer"
                            >
                              <Trash2 className="w-3 h-3" />
                            </button>
                          </div>
                        ) : (
                          <div key={acIdx} className="text-[11px] text-emerald-200/90 font-mono leading-relaxed">
                            • {ac}
                          </div>
                        )
                      )}
                    </div>

                    {/* Stakeholder Clarification Note per Requirement */}
                    {isEditing && (
                      <div>
                        <span className="text-[10px] text-slate-400 block mb-1">Stakeholder Clarification Notes:</span>
                        <input
                          type="text"
                          value={req.reviewer_notes || ''}
                          onChange={(e) => updateReq(idx, { reviewer_notes: e.target.value })}
                          placeholder="Add clarification note or policy value (e.g., 15 min timeout)..."
                          className="w-full bg-slate-950 border border-slate-700 rounded px-2.5 py-1.5 text-xs text-slate-200"
                        />
                      </div>
                    )}

                    {/* Collapsible Source Statement & Per-Requirement RAG Evidence */}
                    {showEvidence && (
                      <div className="p-3 rounded-xl bg-slate-950/90 border border-slate-800 space-y-2.5 text-[11px]">
                        <div>
                          <span className="text-slate-400 font-semibold block">Originating Use Case Source Statement:</span>
                          <p className="text-slate-200 italic mt-0.5">"{req.source_statement || 'Direct Use Case Input'}"</p>
                        </div>

                        <div className="space-y-1.5 pt-2 border-t border-slate-800">
                          <span className="text-slate-400 font-semibold block">
                            Retrieved RAG Evidence for {req.id}:
                          </span>
                          {(req.supporting_evidence || []).length > 0 ? (
                            req.supporting_evidence.map((ev: any, evIdx: number) => (
                              <div key={evIdx} className="p-2 rounded bg-slate-900 border border-slate-800 space-y-1">
                                <div className="flex items-center justify-between gap-2">
                                  <span className="font-semibold text-cyan-300">{ev.title}</span>
                                  <span className="font-mono text-[10px] text-slate-400">
                                    {Math.round((ev.similarity_score || 0) * 100)}% similarity
                                  </span>
                                </div>
                                <div className="text-[10px] text-slate-400">
                                  {ev.source} • {ev.file_path}
                                </div>
                                <p className="text-slate-300 leading-relaxed">{ev.excerpt || ev.snippet}</p>
                              </div>
                            ))
                          ) : (
                            <p className="text-slate-500">No close knowledge-base passage found; verify manually with domain stakeholder.</p>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}

              {/* Session Reviewer Notes */}
              <div className="glass-panel p-4 rounded-xl border border-slate-800 space-y-2">
                <label className="text-xs font-semibold text-slate-300 block">
                  Overall Verification Sign-off Notes <span className="text-slate-500 font-normal">(recorded in audit log)</span>
                </label>
                <input
                  type="text"
                  value={reviewerNotes}
                  onChange={(e) => setReviewerNotes(e.target.value)}
                  placeholder="e.g., Verified FR/SEC/PR/NFR/CR decomposition with clinical and security leads"
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-100 focus:outline-none focus:border-cyan-500"
                />
              </div>
            </div>

            {/* Right 4 cols: Confidence, Clarifications & Top RAG Sources */}
            <div className="lg:col-span-4 space-y-4">
              {analysisResult.confidence && (
                <ConfidenceMeter confidence={analysisResult.confidence} />
              )}

              {analysisResult.quality_analysis?.clarification_questions?.length > 0 && (
                <div className="glass-panel p-4 rounded-xl border border-amber-800/50 bg-amber-950/15 space-y-2 text-xs">
                  <h4 className="font-bold text-amber-300 flex items-center gap-1.5">
                    <HelpCircle className="w-4 h-4" />
                    Stakeholder Clarifications Flagged ({analysisResult.quality_analysis.clarification_questions.length})
                  </h4>
                  <div className="space-y-1 max-h-48 overflow-y-auto pr-1">
                    {analysisResult.quality_analysis.clarification_questions.map((q: string, i: number) => (
                      <p key={i} className="text-[11px] text-amber-100/90">• {q}</p>
                    ))}
                  </div>
                </div>
              )}

              <div className="glass-panel p-4 rounded-xl border border-slate-800 space-y-2.5">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                  <BookOpen className="w-4 h-4 text-cyan-400" />
                  Supporting RAG Documents ({analysisResult.citations?.length || 0})
                </h4>
                <div className="space-y-2 max-h-[420px] overflow-y-auto pr-1">
                  {(analysisResult.citations || []).map((c: any, i: number) => (
                    <CitationBadge key={i} citation={c} />
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* STEP 3: STANDARD IEEE 830 / ISO 29148 SRS DOCUMENT                  */}
      {/* =================================================================== */}
      {step === 3 && proceedResult && (
        <div className="space-y-5">
          <div className="glass-panel p-5 rounded-2xl border border-emerald-500/40 bg-emerald-950/15 flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800">
                IEEE Std 830 / ISO/IEC/IEEE 29148 Generated ({proceedResult.verified_count} Verified Requirements)
              </span>
              <h3 className="text-base font-bold text-slate-100 mt-1.5">
                {proceedResult.srs_artifact?.title}
              </h3>
              <p className="text-xs text-slate-400">
                Artifact ID: <span className="font-mono text-cyan-300">{proceedResult.srs_artifact?.id}</span> • Saved to Requirements Registry &amp; Traceability Matrix
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={handleCopySrs}
                className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 flex items-center gap-1.5 cursor-pointer"
              >
                {copiedSrs ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                <span>{copiedSrs ? 'Copied' : 'Copy Markdown'}</span>
              </button>
              <button
                type="button"
                onClick={handleDownloadSrs}
                className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 flex items-center gap-1.5 cursor-pointer"
              >
                <Download className="w-3.5 h-3.5 text-cyan-400" />
                <span>Download .md</span>
              </button>
              <button
                type="button"
                onClick={() => window.print()}
                className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 flex items-center gap-1.5 cursor-pointer"
              >
                <Printer className="w-3.5 h-3.5" />
                <span>Print / PDF</span>
              </button>
              <button
                type="button"
                onClick={() => setStep(4)}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-bold flex items-center gap-1.5 shadow-lg cursor-pointer"
              >
                <span>View SDLC Prediction</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>

          <div className="glass-panel p-6 rounded-2xl border border-slate-800">
            <div className="bg-slate-950/90 border border-slate-800 rounded-xl p-6 overflow-y-auto max-h-[680px] text-xs text-slate-200 leading-relaxed whitespace-pre-wrap font-sans">
              {proceedResult.srs_artifact?.content}
            </div>
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* STEP 4: SDLC PREDICTION & WORKFLOW                                  */}
      {/* =================================================================== */}
      {step === 4 && proceedResult?.sdlc_prediction && (
        <div className="space-y-6">
          <div className="glass-panel p-6 rounded-2xl border border-cyan-500/50 bg-cyan-950/20 flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="space-y-1.5">
              <span className="text-[10px] font-bold uppercase tracking-wider text-cyan-300 bg-cyan-950 px-2.5 py-0.5 rounded border border-cyan-800">
                Predicted Optimal SDLC Model (Rank #1)
              </span>
              <h3 className="text-2xl font-extrabold text-white">
                {proceedResult.sdlc_prediction.recommended_model}
              </h3>
              <p className="text-xs text-slate-300 leading-relaxed max-w-3xl">
                {proceedResult.sdlc_prediction.deterministic_rationale}
              </p>
            </div>

            <div className="flex items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={() => setStep(3)}
                className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 flex items-center gap-1.5 cursor-pointer"
              >
                <FileCode2 className="w-4 h-4 text-cyan-400" />
                <span>Back to IEEE SRS</span>
              </button>
              <button
                type="button"
                onClick={() => navigate('/sdlc')}
                className="px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold flex items-center gap-1.5 cursor-pointer"
              >
                <GitMerge className="w-4 h-4" />
                <span>Open SDLC Tuner</span>
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="lg:col-span-7 glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
              <h4 className="font-bold text-xs text-slate-200 uppercase tracking-wider flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-cyan-400" />
                MCDA Suitability Ranking Across 6 SDLC Models
              </h4>
              <div className="space-y-3.5">
                {proceedResult.sdlc_prediction.ranked_models?.map((m: any) => (
                  <div key={m.model_name} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-slate-200 flex items-center gap-2">
                        <span className="w-5 h-5 rounded-full bg-slate-800 text-[10px] flex items-center justify-center font-bold text-cyan-400">
                          {m.rank}
                        </span>
                        {m.model_name}
                      </span>
                      <span className="font-mono font-bold text-cyan-300">{m.score}%</span>
                    </div>
                    <div className="w-full bg-slate-800/80 h-2 rounded-full overflow-hidden">
                      <div
                        className={`h-full transition-all duration-500 ${
                          m.rank === 1 ? 'bg-gradient-to-r from-cyan-500 to-blue-500' : 'bg-slate-600'
                        }`}
                        style={{ width: `${m.score}%` }}
                      />
                    </div>
                    <span className="text-[10px] text-slate-400 block">{m.fit_assessment}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="lg:col-span-5 space-y-4">
              <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-2.5">
                <h4 className="font-bold text-xs text-slate-200 uppercase tracking-wider flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-cyan-400" />
                  Qwen2.5:3b Architectural Rationale
                </h4>
                <p className="text-xs text-slate-300 leading-relaxed whitespace-pre-wrap bg-slate-950/70 p-3.5 rounded-xl border border-slate-800">
                  {proceedResult.sdlc_prediction.llm_explanation}
                </p>
              </div>

              <div className="glass-panel p-5 rounded-2xl border border-slate-800 space-y-2.5">
                <h4 className="font-bold text-xs text-slate-200 uppercase tracking-wider">
                  Derived Project Decision Factors (1–5)
                </h4>
                <div className="grid grid-cols-2 gap-2 text-[11px]">
                  {Object.entries(proceedResult.sdlc_prediction.derived_factors || {}).map(([k, v]: [string, any]) => (
                    <div key={k} className="flex items-center justify-between px-2.5 py-1.5 rounded bg-slate-900/70 border border-slate-800">
                      <span className="text-slate-400 capitalize truncate mr-2">{k.replace(/_/g, ' ')}</span>
                      <span className="font-mono font-bold text-cyan-300">{v}/5</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          <div className="glass-panel p-6 rounded-2xl border border-slate-800 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h4 className="font-bold text-xs text-slate-200 uppercase tracking-wider flex items-center gap-2">
                <Workflow className="w-4 h-4 text-cyan-400" />
                Project-Specific 8-Phase SDLC Workflow &amp; Human Approval Gates
              </h4>
              <button
                type="button"
                onClick={() => navigate('/sdlc/workflow')}
                className="text-xs text-cyan-400 hover:text-cyan-300 flex items-center gap-1 cursor-pointer"
              >
                <span>Full Workflow View</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>

            <div className="space-y-2.5">
              {(proceedResult.sdlc_prediction.recommended_workflow_phases || []).map((p: any) => {
                const isExp = expandedPhase === p.phase_number;
                return (
                  <div key={p.phase_number} className="rounded-xl border border-slate-800 bg-slate-900/50 overflow-hidden">
                    <div
                      onClick={() => setExpandedPhase(isExp ? null : p.phase_number)}
                      className="p-3.5 flex items-center justify-between cursor-pointer hover:bg-slate-900/80"
                    >
                      <div className="flex items-center gap-3">
                        <span className="w-6 h-6 rounded-full bg-cyan-950 text-cyan-300 border border-cyan-800 flex items-center justify-center text-xs font-bold font-mono">
                          {p.phase_number}
                        </span>
                        <div>
                          <div className="font-semibold text-xs text-slate-100">{p.phase_name}</div>
                          <div className="text-[10px] text-slate-400">
                            Roles: {(p.responsible_roles || []).join(', ')}
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-[10px] px-2 py-0.5 rounded bg-amber-950/70 text-amber-300 border border-amber-800 font-medium">
                          Gate: {p.human_approval_gate}
                        </span>
                        {isExp ? <ChevronUp className="w-4 h-4 text-slate-400" /> : <ChevronDown className="w-4 h-4 text-slate-400" />}
                      </div>
                    </div>

                    {isExp && (
                      <div className="p-4 border-t border-slate-800 bg-slate-950/60 grid grid-cols-1 md:grid-cols-3 gap-4 text-[11px]">
                        <div>
                          <span className="font-semibold text-slate-300 block mb-1">Key Activities</span>
                          <ul className="list-disc list-inside text-slate-400 space-y-0.5">
                            {(p.key_activities || []).map((a: string, i: number) => <li key={i}>{a}</li>)}
                          </ul>
                        </div>
                        <div>
                          <span className="font-semibold text-blue-300 block mb-1">Security &amp; Testing</span>
                          <ul className="list-disc list-inside text-slate-400 space-y-0.5">
                            {(p.security_activities || []).map((a: string, i: number) => <li key={i}>{a}</li>)}
                            {(p.testing_activities || []).map((a: string, i: number) => <li key={`t-${i}`}>{a}</li>)}
                          </ul>
                        </div>
                        <div>
                          <span className="font-semibold text-emerald-300 block mb-1">Deliverables &amp; Exit</span>
                          <ul className="list-disc list-inside text-slate-400 space-y-0.5">
                            {(p.deliverables || []).map((d: string, i: number) => <li key={i}>{d}</li>)}
                          </ul>
                          {p.exit_criteria && (
                            <p className="text-slate-300 mt-1.5"><strong>Exit:</strong> {p.exit_criteria}</p>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
