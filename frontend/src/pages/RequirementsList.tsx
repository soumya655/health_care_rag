import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ListChecks, Filter, Search, Plus, CheckCircle,
  AlertTriangle, ChevronRight, Shield, Lock, FileCode
} from 'lucide-react';
import { listRequirements, updateRequirement } from '../services/api';
import { RequirementCard } from '../components/RequirementCard';

export const RequirementsList: React.FC = () => {
  const navigate = useNavigate();
  const [requirements, setRequirements] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('All');
  const [priorityFilter, setPriorityFilter] = useState('All');
  const [statusFilter, setStatusFilter] = useState('All');

  useEffect(() => {
    loadReqs();
  }, [categoryFilter, priorityFilter, statusFilter, search]);

  const loadReqs = async () => {
    try {
      setLoading(true);
      const data = await listRequirements({
        category: categoryFilter,
        priority: priorityFilter,
        status: statusFilter,
        search: search
      });
      setRequirements(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (id: string) => {
    try {
      await updateRequirement(id, { approval_status: "Approved", change_summary: "Approved via Requirements Registry" });
      await loadReqs();
    } catch (e) {
      console.error(e);
    }
  };

  const handleReject = async (id: string) => {
    try {
      await updateRequirement(id, { approval_status: "Rejected", change_summary: "Rejected via Requirements Registry" });
      await loadReqs();
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <ListChecks className="w-5 h-5 text-cyan-400" />
            Healthcare Requirements Registry
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Standardized IEEE 29148 requirements repository with multi-label classification, security controls, and approval lifecycle.
          </p>
        </div>

        <button
          onClick={() => navigate('/chat')}
          className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-semibold flex items-center gap-2 shadow-md cursor-pointer"
        >
          <Plus className="w-4 h-4" />
          <span>Elicit New Requirements</span>
        </button>
      </div>

      {/* Filter Bar */}
      <div className="glass-panel p-4 rounded-xl border border-slate-800 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-3 flex-1 min-w-[260px]">
          <div className="relative flex-1">
            <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by ID, title, or clinical keyword..."
              className="w-full bg-slate-900 border border-slate-700 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500"
            />
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Category */}
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-cyan-500"
          >
            <option value="All">All Categories</option>
            <option value="Functional">Functional</option>
            <option value="Security">Security</option>
            <option value="Privacy">Privacy</option>
            <option value="Regulatory/Compliance">Regulatory/Compliance</option>
            <option value="Performance">Performance</option>
            <option value="Integration">Integration</option>
          </select>

          {/* Priority */}
          <select
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
            className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-cyan-500"
          >
            <option value="All">All Priorities</option>
            <option value="Critical">Critical</option>
            <option value="High">High</option>
            <option value="Medium">Medium</option>
            <option value="Low">Low</option>
          </select>

          {/* Status */}
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="bg-slate-900 border border-slate-700 text-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-cyan-500"
          >
            <option value="All">All Statuses</option>
            <option value="Draft">Draft</option>
            <option value="Under Review">Under Review</option>
            <option value="Needs Clarification">Needs Clarification</option>
            <option value="Approved">Approved</option>
            <option value="Rejected">Rejected</option>
          </select>
        </div>
      </div>

      {/* Requirements List */}
      <div className="space-y-3">
        {requirements.map((req) => (
          <RequirementCard
            key={req.id}
            requirement={req}
            onApprove={handleApprove}
            onReject={handleReject}
          />
        ))}

        {requirements.length === 0 && (
          <div className="p-12 text-center text-xs text-slate-500 glass-panel rounded-2xl space-y-3">
            <ListChecks className="w-10 h-10 text-slate-600 mx-auto" />
            <p>
              {loading
                ? 'Loading requirements registry...'
                : 'No requirements match your current filters. Enter a prompt in the AI Assistant to extract new requirements.'}
            </p>
          </div>
        )}
      </div>
    </div>
  );
};
