import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Sparkles, Shield, Database, Stethoscope } from 'lucide-react';

interface HeaderProps {
  currentRole: string;
  onRoleChange: (role: string) => void;
}

export const Header: React.FC<HeaderProps> = ({ currentRole, onRoleChange }) => {
  const navigate = useNavigate();

  return (
    <header className="h-14 border-b border-slate-800 bg-slate-950/80 backdrop-blur-md px-6 flex items-center justify-between sticky top-0 z-30 ml-64">
      <div className="flex items-center gap-3">
        <span className="text-xs font-medium text-slate-400">Active Healthcare Domain:</span>
        <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-300 border border-cyan-800 flex items-center gap-1.5">
          <Stethoscope className="w-3.5 h-3.5" /> Acute & Ambulatory EHR
        </span>
      </div>

      <div className="flex items-center gap-4">
        {/* Quick Use Case Button */}
        <button
          onClick={() => navigate('/')}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-medium shadow-md shadow-cyan-950 transition-all cursor-pointer"
        >
          <Sparkles className="w-3.5 h-3.5" />
          <span>Analyze Use Case</span>
        </button>

        {/* Stakeholder Role Selector */}
        <div className="flex items-center gap-2 text-xs">
          <span className="text-slate-400">Stakeholder:</span>
          <select
            value={currentRole}
            onChange={(e) => onRoleChange(e.target.value)}
            className="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-md px-2.5 py-1 focus:outline-none focus:border-cyan-500 cursor-pointer"
          >
            <option value="Doctor">Attending Physician / Doctor</option>
            <option value="Nurse">Registered Nurse (RN)</option>
            <option value="Pharmacist">Clinical Pharmacist</option>
            <option value="LabTech">Laboratory Technologist</option>
            <option value="ComplianceOfficer">Compliance & Privacy Officer</option>
            <option value="SecurityArchitect">Healthcare Security Architect</option>
            <option value="Patient">Patient / Consumer Representative</option>
          </select>
        </div>

        {/* System Badges */}
        <div className="flex items-center gap-2 border-l border-slate-800 pl-4">
          <span className="text-[11px] text-slate-400 flex items-center gap-1">
            <Shield className="w-3.5 h-3.5 text-emerald-400" /> HIPAA Ready
          </span>
          <span className="text-[11px] text-slate-400 flex items-center gap-1">
            <Database className="w-3.5 h-3.5 text-cyan-400" /> 58 Curated Docs
          </span>
        </div>
      </div>
    </header>
  );
};
