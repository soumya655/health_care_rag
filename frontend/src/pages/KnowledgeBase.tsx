import React, { useState, useEffect } from 'react';
import {
  BookOpen, Folder, FileText, RefreshCw, Shield,
  Database, Search, ChevronRight, CheckCircle2
} from 'lucide-react';
import { getKnowledgeOverview, getKnowledgeFile, rebuildKnowledgeBase } from '../services/api';

export const KnowledgeBase: React.FC = () => {
  const [overview, setOverview] = useState<any>(null);
  const [selectedFile, setSelectedFile] = useState<any>(null);
  const [fileContent, setFileContent] = useState<any>(null);
  const [activeCategory, setActiveCategory] = useState<string>('healthcare');
  const [loading, setLoading] = useState(true);
  const [rebuilding, setRebuilding] = useState(false);
  const [search, setSearch] = useState('');

  useEffect(() => {
    loadKB();
  }, []);

  const loadKB = async () => {
    try {
      setLoading(true);
      const data = await getKnowledgeOverview();
      setOverview(data);
      if (data?.categories) {
        const firstCat = Object.keys(data.categories)[0] || 'healthcare';
        setActiveCategory(firstCat);
        if (data.categories[firstCat]?.length > 0) {
          loadFile(firstCat, data.categories[firstCat][0].filename);
        }
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const loadFile = async (category: string, filename: string) => {
    try {
      const data = await getKnowledgeFile(category, filename);
      setFileContent(data);
      setSelectedFile({ category, filename });
    } catch (e) {
      console.error(e);
    }
  };

  const handleRebuild = async () => {
    if (!confirm("Re-index all 58 curated documents into the local ChromaDB vector store?")) return;
    try {
      setRebuilding(true);
      await rebuildKnowledgeBase();
      await loadKB();
      alert("Vector store successfully re-indexed!");
    } catch (e: any) {
      alert(`Error rebuilding index: ${e.message}`);
    } finally {
      setRebuilding(false);
    }
  };

  const categories = overview?.categories || {};
  const currentFiles = categories[activeCategory] || [];
  const filteredFiles = currentFiles.filter((f: any) =>
    f.title.toLowerCase().includes(search.toLowerCase()) ||
    f.filename.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      {/* Header Bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-cyan-400" />
            Curated Healthcare Domain Knowledge Base
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            58 Version-Controlled, Curated Documents Across 8 Core Clinical & Regulatory Categories with Preserved YAML Frontmatter.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300 font-mono flex items-center gap-2">
            <Database className="w-4 h-4 text-cyan-400" />
            <span>{overview?.indexed_chunks || 221} Vector Chunks</span>
          </div>

          <button
            onClick={handleRebuild}
            disabled={rebuilding}
            className="px-3.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-slate-700 text-xs font-semibold flex items-center gap-1.5 transition-colors cursor-pointer"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${rebuilding ? 'animate-spin' : ''}`} />
            <span>{rebuilding ? 'Rebuilding Index...' : 'Re-index Vector Store'}</span>
          </button>
        </div>
      </div>

      {/* Category Pills Navigation */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs">
        {Object.keys(categories).map((catKey) => (
          <button
            key={catKey}
            onClick={() => {
              setActiveCategory(catKey);
              if (categories[catKey]?.length > 0) {
                loadFile(catKey, categories[catKey][0].filename);
              }
            }}
            className={`px-3 py-1.5 rounded-lg border text-xs font-medium capitalize shrink-0 transition-all cursor-pointer ${
              activeCategory === catKey
                ? 'bg-cyan-600 text-white border-cyan-500 shadow-md shadow-cyan-950'
                : 'bg-slate-900/60 text-slate-400 border-slate-800 hover:border-slate-700 hover:text-slate-200'
            }`}
          >
            {catKey} ({categories[catKey]?.length || 0})
          </button>
        ))}
      </div>

      {/* Two Column Layout: File Explorer & Document Viewer */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Document Explorer (1 col) */}
        <div className="glass-panel rounded-2xl border border-slate-800 p-4 space-y-3">
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={`Search in ${activeCategory}...`}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
            />
          </div>

          <div className="space-y-1.5 max-h-[620px] overflow-y-auto pr-1">
            {filteredFiles.map((file: any) => (
              <div
                key={file.filename}
                onClick={() => loadFile(activeCategory, file.filename)}
                className={`p-2.5 rounded-xl border text-xs cursor-pointer transition-all ${
                  selectedFile?.filename === file.filename
                    ? 'bg-cyan-950/40 border-cyan-500/60 shadow-md'
                    : 'bg-slate-900/40 border-slate-800/80 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-slate-200 truncate">{file.title}</span>
                  <ChevronRight className="w-3 h-3 text-slate-500 shrink-0" />
                </div>
                <div className="flex items-center justify-between text-[10px] text-slate-400 mt-1">
                  <span className="truncate">{file.source || 'Standard Reference'}</span>
                  <span className="font-mono text-slate-500">{file.jurisdiction || 'General'}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Document Reader & Frontmatter Inspector (2 cols) */}
        <div className="lg:col-span-2 glass-panel rounded-2xl border border-slate-800 p-6 flex flex-col space-y-4 min-h-[650px]">
          {fileContent ? (
            <>
              {/* Frontmatter Metadata Card */}
              <div className="p-4 bg-slate-950/80 border border-slate-800 rounded-xl space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <h3 className="font-bold text-sm text-cyan-300">
                    {fileContent.metadata?.title || fileContent.filename}
                  </h3>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800 font-mono">
                    Version {fileContent.metadata?.version || '1.0'}
                  </span>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-[11px] text-slate-400 pt-2 border-t border-slate-800">
                  <div>
                    Category: <strong className="text-slate-200 block">{fileContent.metadata?.category || fileContent.category}</strong>
                  </div>
                  <div>
                    Source: <strong className="text-slate-200 block truncate">{fileContent.metadata?.source || 'Standard Framework'}</strong>
                  </div>
                  <div>
                    Jurisdiction: <strong className="text-slate-200 block">{fileContent.metadata?.jurisdiction || 'Global'}</strong>
                  </div>
                  <div>
                    Effective Date: <strong className="text-slate-200 block">{fileContent.metadata?.effective_date || '2024'}</strong>
                  </div>
                </div>

                {fileContent.metadata?.applicability && (
                  <div className="text-[11px] text-slate-400 pt-1">
                    Applicability: <span className="text-slate-300">{fileContent.metadata.applicability}</span>
                  </div>
                )}
              </div>

              {/* Markdown Content */}
              <div className="flex-1 bg-slate-950/40 border border-slate-800/80 rounded-xl p-5 overflow-y-auto max-h-[480px] text-xs text-slate-200 leading-relaxed space-y-3 whitespace-pre-wrap font-sans">
                {fileContent.content}
              </div>
            </>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-slate-500 space-y-2">
              <BookOpen className="w-10 h-10 text-slate-700" />
              <p className="text-xs">Select a knowledge document from the explorer to read.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
