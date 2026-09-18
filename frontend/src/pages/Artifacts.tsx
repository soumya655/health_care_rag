import React, { useState, useEffect } from 'react';
import {
  FileCode2, Sparkles, Download, Copy, Check,
  BookOpen, Layers, RefreshCw, FileText
} from 'lucide-react';
import { listArtifacts, generateArtifact, getArtifact } from '../services/api';

export const Artifacts: React.FC = () => {
  const [artifacts, setArtifacts] = useState<any[]>([]);
  const [selectedArtifact, setSelectedArtifact] = useState<any>(null);
  const [artifactType, setArtifactType] = useState('SRS');
  const [title, setTitle] = useState('');
  const [scope, setScope] = useState('');
  const [generating, setGenerating] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    loadArtifactsList();
  }, []);

  const loadArtifactsList = async () => {
    try {
      const data = await listArtifacts();
      setArtifacts(data);
      if (data.length > 0 && !selectedArtifact) {
        loadDetail(data[0].id);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const loadDetail = async (id: string) => {
    try {
      const art = await getArtifact(id);
      setSelectedArtifact(art);
    } catch (e) {
      console.error(e);
    }
  };

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const res = await generateArtifact(artifactType, title || undefined, scope || undefined);
      await loadArtifactsList();
      setSelectedArtifact(res);
    } catch (e: any) {
      alert(`Error generating artifact: ${e.message}`);
    } finally {
      setGenerating(false);
    }
  };

  const handleCopy = () => {
    if (selectedArtifact?.content) {
      navigator.clipboard.writeText(selectedArtifact.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <FileCode2 className="w-5 h-5 text-cyan-400" />
            Healthcare Engineering Artifact Generator
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Formal ISO 29148 Software Requirements Specifications (SRS), Agile User Stories, Clinical Use Cases, and Traceability Matrices.
          </p>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-2">
          <select
            value={artifactType}
            onChange={(e) => setArtifactType(e.target.value)}
            className="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2 focus:outline-none focus:border-cyan-500"
          >
            <option value="SRS">Software Requirements Spec (SRS)</option>
            <option value="UserStories">Agile User Stories & Gherkin</option>
            <option value="UseCases">Clinical Use Case Detailed Specs</option>
            <option value="TraceabilityMatrix">Traceability Matrix (RTM)</option>
          </select>

          <button
            onClick={handleGenerate}
            disabled={generating}
            className="px-4 py-2 rounded-lg bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-semibold flex items-center gap-2 shadow-md cursor-pointer transition-all disabled:bg-slate-800"
          >
            {generating ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Sparkles className="w-3.5 h-3.5" />}
            <span>{generating ? 'Synthesizing with Qwen...' : 'Generate Artifact'}</span>
          </button>
        </div>
      </div>

      {/* Grid: Artifact History & Viewer */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Col: Artifacts History List (1 col) */}
        <div className="glass-panel p-4 rounded-2xl border border-slate-800 space-y-3">
          <h3 className="font-bold text-xs text-slate-300 uppercase tracking-wider">
            Generated Artifact Registry ({artifacts.length})
          </h3>

          <div className="space-y-2 max-h-[600px] overflow-y-auto pr-1">
            {artifacts.map((art) => (
              <div
                key={art.id}
                onClick={() => loadDetail(art.id)}
                className={`p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                  selectedArtifact?.id === art.id
                    ? 'bg-cyan-950/40 border-cyan-500/60 shadow-md'
                    : 'bg-slate-900/50 border-slate-800 hover:border-slate-700'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <span className="font-semibold text-slate-200 truncate">{art.title}</span>
                  <span className="text-[10px] px-1.5 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800 font-mono shrink-0">
                    {art.artifact_type}
                  </span>
                </div>
                <div className="flex items-center justify-between text-[10px] text-slate-400 mt-2">
                  <span className="font-mono">{art.id}</span>
                  <span>{new Date(art.created_at).toLocaleDateString()}</span>
                </div>
              </div>
            ))}

            {artifacts.length === 0 && (
              <div className="p-8 text-center text-xs text-slate-500">
                No artifacts generated yet. Click 'Generate Artifact' to synthesize formal documentation.
              </div>
            )}
          </div>
        </div>

        {/* Right Col: Document Viewer & Exporter (2 cols) */}
        <div className="lg:col-span-2 glass-panel p-6 rounded-2xl border border-slate-800 flex flex-col space-y-4 min-h-[600px]">
          {selectedArtifact ? (
            <>
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div>
                  <h3 className="font-bold text-sm text-slate-100">{selectedArtifact.title}</h3>
                  <p className="text-[11px] text-slate-400">
                    ID: {selectedArtifact.id} • Version: {selectedArtifact.version} • Created: {new Date(selectedArtifact.created_at).toLocaleString()}
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={handleCopy}
                    className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium border border-slate-700 flex items-center gap-1.5 cursor-pointer"
                  >
                    {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                    <span>{copied ? 'Copied' : 'Copy Markdown'}</span>
                  </button>
                </div>
              </div>

              {/* Markdown Content Viewer */}
              <div className="flex-1 bg-slate-950/80 border border-slate-800 rounded-xl p-5 overflow-y-auto max-h-[520px] font-sans text-xs text-slate-200 leading-relaxed whitespace-pre-wrap">
                {selectedArtifact.content}
              </div>
            </>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-slate-500 space-y-2">
              <FileText className="w-10 h-10 text-slate-700" />
              <p className="text-xs">Select or generate an artifact to preview.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
