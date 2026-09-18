import React, { useState } from 'react';
import { BookOpen, ChevronDown, ChevronUp, ExternalLink } from 'lucide-react';

interface CitationProps {
  citation: {
    title: string;
    category: string;
    source: string;
    jurisdiction: string;
    file_path: string;
    snippet: string;
    similarity_score: number;
    heading?: string;
  };
}

export const CitationBadge: React.FC<CitationProps> = ({ citation }) => {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="border border-slate-800 bg-slate-900/60 rounded-lg p-2.5 text-xs transition-all hover:border-slate-700">
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-start gap-2">
          <BookOpen className="w-3.5 h-3.5 text-cyan-400 mt-0.5 shrink-0" />
          <div>
            <h4 className="font-semibold text-slate-200 hover:text-cyan-300 cursor-pointer flex items-center gap-1.5"
                onClick={() => setExpanded(!expanded)}>
              {citation.title}
              <span className="text-[10px] px-1.5 py-0.2 rounded bg-cyan-950 text-cyan-400 border border-cyan-800">
                {citation.category}
              </span>
            </h4>
            <p className="text-[10px] text-slate-400">
              Source: {citation.source} • Jurisdiction: {citation.jurisdiction}
              {citation.heading && ` • ${citation.heading}`}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-[10px] font-mono text-slate-400 bg-slate-800 px-1.5 py-0.5 rounded">
            {Math.round(citation.similarity_score * 100)}% match
          </span>
          <button
            onClick={() => setExpanded(!expanded)}
            className="text-slate-400 hover:text-slate-200 p-1"
          >
            {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
          </button>
        </div>
      </div>

      {expanded && (
        <div className="mt-2.5 pt-2.5 border-t border-slate-800/80 text-[11px] text-slate-300 leading-relaxed bg-slate-950/50 p-2 rounded">
          <p className="font-mono text-[10px] text-slate-400 mb-1">
            File: data/knowledge_base/{citation.file_path}
          </p>
          <div className="whitespace-pre-wrap">{citation.snippet}</div>
        </div>
      )}
    </div>
  );
};
