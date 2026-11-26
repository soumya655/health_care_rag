import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { fetchHealth } from './services/api';

// Pages
import { UseCaseAnalyzer } from './pages/UseCaseAnalyzer';
import { Dashboard } from './pages/Dashboard';
import { ChatAssistant } from './pages/ChatAssistant';
import { StakeholderInterview } from './pages/StakeholderInterview';
import { RequirementsList } from './pages/RequirementsList';
import { RequirementDetail } from './pages/RequirementDetail';
import { Documents } from './pages/Documents';
import { KnowledgeBase } from './pages/KnowledgeBase';
import { AnalysisCenter } from './pages/AnalysisCenter';
import { SecurityPrivacy } from './pages/SecurityPrivacy';
import { ComplianceCenter } from './pages/ComplianceCenter';
import { RiskRegister } from './pages/RiskRegister';
import { SDLCRecommendation } from './pages/SDLCRecommendation';
import { SDLCWorkflow } from './pages/SDLCWorkflow';
import { Artifacts } from './pages/Artifacts';
import { TraceabilityMatrix } from './pages/TraceabilityMatrix';
import { ApprovalCenter } from './pages/ApprovalCenter';
import { AuditLog } from './pages/AuditLog';
import { EvaluationSettings } from './pages/EvaluationSettings';

function App() {
  const [currentRole, setCurrentRole] = useState<string>('Doctor');
  const [ollamaStatus, setOllamaStatus] = useState<{ available: boolean; model: string }>({
    available: true,
    model: 'qwen2.5:3b',
  });

  useEffect(() => {
    const checkOllamaHealth = async () => {
      try {
        const health = await fetchHealth();
        if (health) {
          setOllamaStatus({
            available: health.ollama?.available ?? health.ollama_connected ?? false,
            model: health.ollama?.target_model || health.model_name || 'qwen2.5:3b',
          });
        }
      } catch (err) {
        console.warn('Backend/Ollama health check warning:', err);
      }
    };

    checkOllamaHealth();
    const interval = setInterval(checkOllamaHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <BrowserRouter>
      <div className="flex min-h-screen bg-slate-950 text-slate-100 font-sans antialiased">
        {/* Fixed Left Navigation Sidebar */}
        <Sidebar ollamaStatus={ollamaStatus} />

        {/* Main Application Area (offset by sidebar width) */}
        <div className="flex-1 flex flex-col min-w-0">
          {/* Top Sticky Header */}
          <Header currentRole={currentRole} onRoleChange={setCurrentRole} />

          {/* Page Routing Views */}
          <main className="flex-1 ml-64 bg-slate-950 pb-16 overflow-y-auto">
            <Routes>
              {/* Core Workflow */}
              <Route path="/" element={<UseCaseAnalyzer currentRole={currentRole} />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/chat" element={<ChatAssistant currentRole={currentRole} />} />
              <Route path="/interview" element={<StakeholderInterview currentRole={currentRole} />} />

              {/* Requirements & Ingestion */}
              <Route path="/requirements" element={<RequirementsList />} />
              <Route path="/requirements/:id" element={<RequirementDetail />} />
              <Route path="/documents" element={<Documents />} />
              <Route path="/knowledge" element={<KnowledgeBase />} />
              <Route path="/analysis" element={<AnalysisCenter />} />

              {/* Governance & Safety */}
              <Route path="/security" element={<SecurityPrivacy />} />
              <Route path="/privacy" element={<SecurityPrivacy />} />
              <Route path="/compliance" element={<ComplianceCenter />} />
              <Route path="/risk" element={<RiskRegister />} />

              {/* Engineering & SDLC */}
              <Route path="/sdlc" element={<SDLCRecommendation />} />
              <Route path="/sdlc/workflow" element={<SDLCWorkflow />} />
              <Route path="/artifacts" element={<Artifacts />} />
              <Route path="/traceability" element={<TraceabilityMatrix />} />

              {/* Verification & System */}
              <Route path="/approvals" element={<ApprovalCenter />} />
              <Route path="/audit" element={<AuditLog />} />
              <Route path="/evaluation" element={<EvaluationSettings />} />

              {/* Fallback */}
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>
        </div>
      </div>
    </BrowserRouter>
  );
}

export default App;
