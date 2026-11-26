const API_BASE = '/api';

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`);
  return res.json();
}

export async function fetchDashboardStats() {
  const res = await fetch(`${API_BASE}/dashboard/stats`);
  return res.json();
}

export async function sendChatPrompt(
  prompt: string,
  stakeholderRole: string = "Doctor",
  conversationHistory?: Array<{ role: string; content: string }>
) {
  const res = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      prompt,
      stakeholder_role: stakeholderRole,
      conversation_history: conversationHistory
    })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Network request failed' }));
    throw new Error(err.detail || 'Failed to send prompt');
  }
  return res.json();
}

export async function startInterview(role: string, domain: string, initialStatement?: string) {
  const res = await fetch(`${API_BASE}/interviews/start`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ stakeholder_role: role, clinical_domain: domain, initial_statement: initialStatement })
  });
  return res.json();
}

export async function respondInterview(interviewId: string, message: string) {
  const res = await fetch(`${API_BASE}/interviews/${interviewId}/respond`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message })
  });
  return res.json();
}

export async function listInterviews() {
  const res = await fetch(`${API_BASE}/interviews`);
  return res.json();
}

export async function getInterview(id: string) {
  const res = await fetch(`${API_BASE}/interviews/${id}`);
  return res.json();
}

export async function listDocuments() {
  const res = await fetch(`${API_BASE}/documents`);
  return res.json();
}

export async function getDocument(id: string) {
  const res = await fetch(`${API_BASE}/documents/${id}`);
  return res.json();
}

export async function uploadDocumentFile(file: File, category: string) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('document_category', category);
  const res = await fetch(`${API_BASE}/documents/upload`, {
    method: 'POST',
    body: formData
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Upload failed' }));
    throw new Error(err.detail || 'Upload failed');
  }
  return res.json();
}

export async function deleteDocument(id: string) {
  const res = await fetch(`${API_BASE}/documents/${id}`, { method: 'DELETE' });
  return res.json();
}

export async function getKnowledgeOverview() {
  const res = await fetch(`${API_BASE}/knowledge`);
  return res.json();
}

export async function getKnowledgeFile(category: string, filename: string) {
  const res = await fetch(`${API_BASE}/knowledge/file/${category}/${filename}`);
  return res.json();
}

export async function rebuildKnowledgeBase() {
  const res = await fetch(`${API_BASE}/knowledge/rebuild`, { method: 'POST' });
  return res.json();
}

export async function listRequirements(filters: { category?: string; priority?: string; status?: string; search?: string } = {}) {
  const params = new URLSearchParams();
  if (filters.category) params.append('category', filters.category);
  if (filters.priority) params.append('priority', filters.priority);
  if (filters.status) params.append('approval_status', filters.status);
  if (filters.search) params.append('search', filters.search);
  const res = await fetch(`${API_BASE}/requirements?${params.toString()}`);
  return res.json();
}

export async function getRequirement(id: string) {
  const res = await fetch(`${API_BASE}/requirements/${id}`);
  return res.json();
}

export async function updateRequirement(id: string, payload: any) {
  const res = await fetch(`${API_BASE}/requirements/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function analyzeQuality(statement: string) {
  const res = await fetch(`${API_BASE}/analysis/quality`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ statement })
  });
  return res.json();
}

export async function analyzeConflicts(statement: string) {
  const res = await fetch(`${API_BASE}/analysis/conflicts`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ statement })
  });
  return res.json();
}

export async function analyzeSecurity(statement: string) {
  const res = await fetch(`${API_BASE}/security/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ statement })
  });
  return res.json();
}

export async function analyzePrivacy(statement: string) {
  const res = await fetch(`${API_BASE}/privacy/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ statement })
  });
  return res.json();
}

export async function analyzeCompliance(statement: string) {
  const res = await fetch(`${API_BASE}/compliance/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ statement })
  });
  return res.json();
}

export async function getRiskRegister() {
  const res = await fetch(`${API_BASE}/risk/register`);
  return res.json();
}

export async function analyzeRisk(statement: string, reqId?: string) {
  const res = await fetch(`${API_BASE}/risk/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ statement, requirement_id: reqId })
  });
  return res.json();
}

export async function recommendSDLC(factors: any) {
  const res = await fetch(`${API_BASE}/sdlc/recommend`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(factors)
  });
  return res.json();
}

export async function getLatestSDLC() {
  const res = await fetch(`${API_BASE}/sdlc/latest`);
  return res.json();
}

export async function deriveFactorsFromText(description: string) {
  const res = await fetch(`${API_BASE}/sdlc/derive-factors`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ description })
  });
  return res.json();
}

export async function generateArtifact(type: string, title?: string, scope?: string, reqIds?: string[]) {
  const endpointMap: Record<string, string> = {
    SRS: `${API_BASE}/artifacts/srs`,
    UserStories: `${API_BASE}/artifacts/user-stories`,
    UseCases: `${API_BASE}/artifacts/use-cases`,
    TraceabilityMatrix: `${API_BASE}/artifacts/traceability`
  };
  const url = endpointMap[type] || `${API_BASE}/artifacts/srs`;
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ artifact_type: type, title, scope_description: scope, requirement_ids: reqIds })
  });
  return res.json();
}

export async function listArtifacts() {
  const res = await fetch(`${API_BASE}/artifacts`);
  return res.json();
}

export async function getArtifact(id: string) {
  const res = await fetch(`${API_BASE}/artifacts/${id}`);
  return res.json();
}

export async function listApprovals() {
  const res = await fetch(`${API_BASE}/approvals`);
  return res.json();
}

export async function approveItem(id: string, notes?: string) {
  const res = await fetch(`${API_BASE}/approvals/${id}/approve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ reviewer_id: 'Authorized Human Reviewer', review_notes: notes })
  });
  return res.json();
}

export async function rejectItem(id: string, notes?: string) {
  const res = await fetch(`${API_BASE}/approvals/${id}/reject`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ reviewer_id: 'Authorized Human Reviewer', review_notes: notes })
  });
  return res.json();
}

export async function modifyApprovalItem(id: string, modifiedData: any, notes?: string) {
  const res = await fetch(`${API_BASE}/approvals/${id}/modify`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ reviewer_id: 'Authorized Human Reviewer', review_notes: notes || 'Modified', modified_data: modifiedData })
  });
  return res.json();
}

export async function regenerateApprovalItem(id: string, notes?: string) {
  const res = await fetch(`${API_BASE}/approvals/${id}/regenerate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ reviewer_id: 'Authorized Human Reviewer', review_notes: notes })
  });
  return res.json();
}

export async function listAuditEvents(limit: number = 50) {
  const res = await fetch(`${API_BASE}/audit?limit=${limit}`);
  return res.json();
}

export async function getEvaluationBenchmarks() {
  const res = await fetch(`${API_BASE}/evaluation/benchmarks`);
  return res.json();
}

export async function runEvaluationSuite() {
  const res = await fetch(`${API_BASE}/evaluation/run`, { method: 'POST' });
  return res.json();
}

export async function listEvaluationRuns() {
  const res = await fetch(`${API_BASE}/evaluation/runs`);
  return res.json();
}

export async function analyzeUseCase(payload: {
  use_case: string;
  project_title?: string;
  stakeholder_role?: string;
  domain_context?: string;
}) {
  const res = await fetch(`${API_BASE}/use-case/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Use case analysis failed' }));
    throw new Error(err.detail || 'Use case analysis failed');
  }
  return res.json();
}

export async function proceedUseCase(payload: {
  project_title: string;
  use_case: string;
  stakeholder_role: string;
  verified_requirements: any[];
  citations: any[];
  risks?: any[];
  reviewer_notes?: string;
}) {
  const res = await fetch(`${API_BASE}/use-case/proceed`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Proceeding to IEEE SRS & SDLC failed' }));
    throw new Error(err.detail || 'Proceeding to IEEE SRS & SDLC failed');
  }
  return res.json();
}
