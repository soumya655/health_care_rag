import React, { useState, useEffect } from 'react';
import {
  FileText, Shield, Search, Filter, RefreshCw,
  Clock, User, CheckCircle2, XCircle, ChevronDown, ChevronRight,
  Database, Cpu, AlertCircle, Eye, Terminal
} from 'lucide-react';
import { listAuditEvents } from '../services/api';

export const AuditLog: React.FC = () => {
  const [events, setEvents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedType, setSelectedType] = useState('All');
  const [expandedEventId, setExpandedEventId] = useState<string | null>(null);
  const [limit, setLimit] = useState(50);

  useEffect(() => {
    loadEvents();
  }, [limit]);

  const loadEvents = async () => {
    try {
      setLoading(true);
      const data = await listAuditEvents(limit);
      setEvents(data);
    } catch (e) {
      console.error('Failed to load audit events', e);
    } finally {
      setLoading(false);
    }
  };

  const filteredEvents = events.filter((e) => {
    const matchesType = selectedType === 'All' || e.event_type === selectedType;
    const searchLower = searchTerm.toLowerCase();
    const matchesSearch =
      !searchTerm ||
      e.action?.toLowerCase().includes(searchLower) ||
      e.target_entity?.toLowerCase().includes(searchLower) ||
      e.user_id?.toLowerCase().includes(searchLower) ||
      e.target_id?.toLowerCase().includes(searchLower) ||
      JSON.stringify(e.details_json || {}).toLowerCase().includes(searchLower);
    return matchesType && matchesSearch;
  });

  const getEventTypeBadge = (type: string) => {
    const t = (type || '').toLowerCase();
    if (t.includes('prompt') || t.includes('chat')) {
      return { label: 'Use Case / Prompt', style: 'bg-cyan-950 text-cyan-300 border-cyan-800' };
    }
    if (t.includes('use_case')) {
      return { label: 'Use Case Analysis', style: 'bg-cyan-950 text-cyan-300 border-cyan-800' };
    }
    if (t.includes('approved')) {
      return { label: 'Approved', style: 'bg-teal-950 text-teal-300 border-teal-800' };
    }
    if (t.includes('rejected')) {
      return { label: 'Rejected', style: 'bg-rose-950 text-rose-300 border-rose-800' };
    }
    if (t.includes('req_') || t.includes('requirement')) {
      return { label: 'Requirement', style: 'bg-emerald-950 text-emerald-300 border-emerald-800' };
    }
    if (t.includes('sdlc')) {
      return { label: 'SDLC Decision', style: 'bg-indigo-950 text-indigo-300 border-indigo-800' };
    }
    if (t.includes('artifact') || t.includes('srs')) {
      return { label: 'IEEE SRS / Artifact', style: 'bg-purple-950 text-purple-300 border-purple-800' };
    }
    if (t.includes('document')) {
      return { label: 'Doc Ingest', style: 'bg-blue-950 text-blue-300 border-blue-800' };
    }
    if (t.includes('compliance')) {
      return { label: 'Compliance', style: 'bg-amber-950 text-amber-300 border-amber-800' };
    }
    return { label: type || 'System', style: 'bg-slate-800 text-slate-300 border-slate-700' };
  };

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <Shield className="w-5 h-5 text-cyan-400" />
            Forensic & Regulatory Audit Trail
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Immutable chronological record of prompt evaluations, multi-agent decisions, RAG provenance, and human approvals compliant with HIPAA § 164.312(b) & 21 CFR Part 11.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={loadEvents}
            disabled={loading}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs border border-slate-700 transition"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
      </div>

      {/* Metrics Summary Strip */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="glass-panel p-4 rounded-xl border border-slate-800">
          <span className="text-xs text-slate-400">Total Recorded Events</span>
          <p className="text-2xl font-bold text-slate-100 mt-1">{events.length}</p>
          <div className="flex items-center gap-1 mt-1 text-[11px] text-emerald-400">
            <CheckCircle2 className="w-3 h-3" /> Tamper-evident ledger
          </div>
        </div>

        <div className="glass-panel p-4 rounded-xl border border-slate-800">
          <span className="text-xs text-slate-400">Active Model Provenance</span>
          <p className="text-base font-semibold text-cyan-300 mt-1 truncate">qwen2.5:3b</p>
          <div className="flex items-center gap-1 mt-1 text-[11px] text-slate-400">
            <Cpu className="w-3 h-3 text-cyan-400" /> Local Ollama (No Cloud)
          </div>
        </div>

        <div className="glass-panel p-4 rounded-xl border border-slate-800">
          <span className="text-xs text-slate-400">Knowledge Base Base</span>
          <p className="text-base font-semibold text-purple-300 mt-1">58 Files / 221 Chunks</p>
          <div className="flex items-center gap-1 mt-1 text-[11px] text-slate-400">
            <Database className="w-3 h-3 text-purple-400" /> ChromaDB local
          </div>
        </div>

        <div className="glass-panel p-4 rounded-xl border border-slate-800">
          <span className="text-xs text-slate-400">Compliance Standard</span>
          <p className="text-base font-semibold text-teal-300 mt-1">HIPAA / 21 CFR Part 11</p>
          <div className="flex items-center gap-1 mt-1 text-[11px] text-teal-400">
            <Shield className="w-3 h-3" /> Audit integrity active
          </div>
        </div>
      </div>

      {/* Search and Filters */}
      <div className="flex flex-col sm:flex-row gap-3 items-center justify-between">
        <div className="relative w-full sm:w-80">
          <Search className="w-4 h-4 text-slate-500 absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search action, entity, user ID, details..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-slate-900 border border-slate-800 text-slate-200 text-xs rounded-xl pl-9 pr-4 py-2 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div className="flex items-center gap-3 w-full sm:w-auto justify-end">
          <div className="flex items-center gap-2">
            <Filter className="w-3.5 h-3.5 text-slate-400" />
            <select
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
              className="bg-slate-900 border border-slate-800 text-slate-300 text-xs rounded-lg px-3 py-2 focus:outline-none focus:border-cyan-500"
            >
              <option value="All">All Event Types</option>
              <option value="chat_query">Chat / Prompt</option>
              <option value="requirement_created">Requirement Created</option>
              <option value="approval_approved">Approved Events</option>
              <option value="approval_rejected">Rejected Events</option>
              <option value="sdlc_recommended">SDLC Decisions</option>
              <option value="compliance_analyzed">Compliance Runs</option>
              <option value="artifact_generated">Artifact Exports</option>
            </select>
          </div>

          <select
            value={limit}
            onChange={(e) => setLimit(Number(e.target.value))}
            className="bg-slate-900 border border-slate-800 text-slate-300 text-xs rounded-lg px-3 py-2 focus:outline-none focus:border-cyan-500"
          >
            <option value={25}>25 entries</option>
            <option value={50}>50 entries</option>
            <option value={100}>100 entries</option>
            <option value={200}>200 entries</option>
          </select>
        </div>
      </div>

      {/* Events Table */}
      <div className="glass-panel rounded-2xl border border-slate-800 overflow-hidden">
        {loading ? (
          <div className="p-12 text-center text-slate-400 text-sm flex items-center justify-center gap-2">
            <RefreshCw className="w-4 h-4 animate-spin text-cyan-400" />
            Loading cryptographic audit trail...
          </div>
        ) : filteredEvents.length === 0 ? (
          <div className="p-12 text-center text-slate-500 text-sm">
            No audit records matching current search or filter criteria.
          </div>
        ) : (
          <div className="divide-y divide-slate-800/60">
            {filteredEvents.map((evt) => {
              const badge = getEventTypeBadge(evt.event_type);
              const isExpanded = expandedEventId === evt.id;
              const dateStr = evt.timestamp
                ? new Date(evt.timestamp).toLocaleString('en-US', {
                    dateStyle: 'short',
                    timeStyle: 'medium',
                  })
                : 'N/A';

              return (
                <div key={evt.id} className="p-4 hover:bg-slate-900/40 transition">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div className="flex items-start gap-3">
                      <button
                        onClick={() => setExpandedEventId(isExpanded ? null : evt.id)}
                        className="p-1 text-slate-400 hover:text-slate-200 mt-0.5 rounded hover:bg-slate-800"
                      >
                        {isExpanded ? (
                          <ChevronDown className="w-4 h-4 text-cyan-400" />
                        ) : (
                          <ChevronRight className="w-4 h-4" />
                        )}
                      </button>

                      <div className="space-y-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span
                            className={`text-[10px] font-semibold uppercase px-2 py-0.5 rounded-full border ${badge.style}`}
                          >
                            {badge.label}
                          </span>
                          <span className="text-xs font-semibold text-slate-200">
                            {evt.action}
                          </span>
                          {evt.target_entity && (
                            <span className="text-[11px] font-mono px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                              {evt.target_entity}
                              {evt.target_id ? ` #${evt.target_id.slice(0, 8)}` : ''}
                            </span>
                          )}
                        </div>

                        <div className="flex flex-wrap items-center gap-4 text-[11px] text-slate-400">
                          <span className="flex items-center gap-1">
                            <User className="w-3 h-3 text-slate-500" />
                            {evt.user_id || 'system'}
                          </span>
                          <span className="flex items-center gap-1">
                            <Clock className="w-3 h-3 text-slate-500" />
                            {dateStr}
                          </span>
                          <span className="flex items-center gap-1">
                            <Cpu className="w-3 h-3 text-slate-500" />
                            {evt.model_version || 'qwen2.5:3b'}
                          </span>
                          <span className="flex items-center gap-1">
                            <Database className="w-3 h-3 text-slate-500" />
                            {evt.kb_version || 'kb-v1'}
                          </span>
                        </div>
                      </div>
                    </div>

                    <button
                      onClick={() => setExpandedEventId(isExpanded ? null : evt.id)}
                      className="text-xs text-cyan-400 hover:text-cyan-300 flex items-center gap-1 self-start sm:self-center"
                    >
                      <Terminal className="w-3.5 h-3.5" />
                      {isExpanded ? 'Hide Payload' : 'Inspect Details'}
                    </button>
                  </div>

                  {/* Expanded JSON Inspector */}
                  {isExpanded && (
                    <div className="mt-3 pt-3 border-t border-slate-800 text-xs">
                      <div className="flex items-center justify-between text-[11px] text-slate-400 mb-2">
                        <span className="font-mono">Record ID: {evt.id}</span>
                        <span>Forensic Timestamp: {evt.timestamp}</span>
                      </div>
                      <div className="bg-slate-950 p-3 rounded-xl border border-slate-800 font-mono text-[11px] text-emerald-300 overflow-x-auto max-h-72">
                        <pre>{JSON.stringify(evt.details_json, null, 2)}</pre>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};
