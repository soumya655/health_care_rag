import React, { useState, useEffect } from 'react';
import {
  FileText, UploadCloud, Trash2, Eye, CheckCircle2,
  AlertCircle, Search, FileCode2, RefreshCw
} from 'lucide-react';
import { listDocuments, uploadDocumentFile, deleteDocument, getDocument } from '../services/api';

export const Documents: React.FC = () => {
  const [documents, setDocuments] = useState<any[]>([]);
  const [selectedDoc, setSelectedDoc] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [category, setCategory] = useState('SRS Document');
  const [search, setSearch] = useState('');

  useEffect(() => {
    loadDocs();
  }, []);

  const loadDocs = async () => {
    try {
      setLoading(true);
      const docs = await listDocuments();
      setDocuments(docs);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    try {
      setUploading(true);
      await uploadDocumentFile(files[0], category);
      await loadDocs();
    } catch (err: any) {
      alert(`Upload error: ${err.message}`);
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this document?")) return;
    try {
      await deleteDocument(id);
      if (selectedDoc?.id === id) setSelectedDoc(null);
      await loadDocs();
    } catch (e) {
      console.error(e);
    }
  };

  const handleView = async (id: string) => {
    try {
      const doc = await getDocument(id);
      setSelectedDoc(doc);
    } catch (e) {
      console.error(e);
    }
  };

  const filtered = documents.filter(d =>
    d.filename.toLowerCase().includes(search.toLowerCase()) ||
    d.document_category.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      {/* Header & Upload Area */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <FileText className="w-5 h-5 text-cyan-400" />
            Document Ingestion & Management
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Upload stakeholder transcripts, policies, specifications, and SRS documents (PDF, DOCX, TXT, MD) with automatic structural SRS section detection.
          </p>
        </div>

        {/* Upload Button */}
        <div className="flex items-center gap-3">
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2 focus:outline-none focus:border-cyan-500"
          >
            <option value="SRS Document">SRS Document</option>
            <option value="Healthcare Policy">Healthcare Policy</option>
            <option value="Interview Transcript">Interview Transcript</option>
            <option value="API Specification">API Specification</option>
            <option value="Audit Finding">Audit Finding</option>
          </select>

          <label className="px-4 py-2 rounded-lg bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-semibold flex items-center gap-2 cursor-pointer shadow-md transition-all">
            <UploadCloud className="w-4 h-4" />
            <span>{uploading ? 'Processing & Indexing...' : 'Upload File'}</span>
            <input
              type="file"
              onChange={handleFileUpload}
              accept=".pdf,.docx,.doc,.txt,.md,.markdown"
              className="hidden"
              disabled={uploading}
            />
          </label>
        </div>
      </div>

      {/* Main Grid: Document List & Viewer */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Document List (1 col) */}
        <div className="lg:col-span-1 glass-panel rounded-2xl border border-slate-800 p-4 space-y-3">
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search uploaded documents..."
              className="w-full bg-slate-900 border border-slate-700 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
            />
          </div>

          <div className="space-y-2 max-h-[600px] overflow-y-auto pr-1">
            {filtered.map((doc) => (
              <div
                key={doc.id}
                onClick={() => handleView(doc.id)}
                className={`p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                  selectedDoc?.id === doc.id
                    ? 'bg-cyan-950/40 border-cyan-500/60 shadow-md'
                    : 'bg-slate-900/50 border-slate-800 hover:border-slate-700'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2 truncate">
                    <FileCode2 className="w-4 h-4 text-cyan-400 shrink-0" />
                    <span className="font-semibold text-slate-200 truncate">{doc.filename}</span>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDelete(doc.id);
                    }}
                    className="text-slate-500 hover:text-rose-400 p-1 cursor-pointer"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>

                <div className="flex items-center gap-2 mt-2 text-[10px]">
                  <span className="px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">
                    {doc.file_type.toUpperCase()}
                  </span>
                  <span className="text-slate-400">{(doc.file_size / 1024).toFixed(1)} KB</span>
                  {doc.srs_section_detected ? (
                    <span className="px-1.5 py-0.5 rounded bg-purple-950 text-purple-300 border border-purple-800 font-semibold">
                      SRS Detected
                    </span>
                  ) : (
                    <span className="px-1.5 py-0.5 rounded bg-slate-800 text-slate-400">
                      Standard
                    </span>
                  )}
                </div>
              </div>
            ))}

            {filtered.length === 0 && (
              <div className="p-8 text-center text-xs text-slate-500">
                {loading ? 'Loading documents...' : 'No uploaded documents found. Upload a file above.'}
              </div>
            )}
          </div>
        </div>

        {/* Document Viewer (2 cols) */}
        <div className="lg:col-span-2 glass-panel rounded-2xl border border-slate-800 p-6 flex flex-col min-h-[500px]">
          {selectedDoc ? (
            <div className="space-y-4 flex-1 flex flex-col">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div>
                  <h3 className="font-bold text-sm text-slate-100">{selectedDoc.filename}</h3>
                  <p className="text-[11px] text-slate-400">
                    Category: {selectedDoc.document_category} • Size: {(selectedDoc.file_size / 1024).toFixed(1)} KB
                  </p>
                </div>
                {selectedDoc.srs_section_detected && (
                  <span className="text-xs px-2.5 py-1 rounded-full bg-purple-950 text-purple-300 border border-purple-800 font-medium">
                    SRS Structural Section Context Preserved
                  </span>
                )}
              </div>

              {/* Extracted Text View */}
              <div className="flex-1 bg-slate-950/80 border border-slate-800 rounded-xl p-4 font-mono text-xs text-slate-300 whitespace-pre-wrap overflow-y-auto max-h-[520px]">
                {selectedDoc.raw_content || 'No text extracted.'}
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-slate-500 space-y-3">
              <Eye className="w-10 h-10 text-slate-700" />
              <p className="text-xs">Select a document from the left list to view extracted text and metadata.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
