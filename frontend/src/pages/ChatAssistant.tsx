import React, { useState, useRef, useEffect } from 'react';
import {
  Send, Shield, BookOpen, HelpCircle, CheckCircle,
  RefreshCw, Cpu, MessageSquare, Sparkles, AlertCircle
} from 'lucide-react';
import { sendChatPrompt } from '../services/api';
import { ConfidenceMeter } from '../components/ConfidenceMeter';
import { CitationBadge } from '../components/CitationBadge';
import { RequirementCard } from '../components/RequirementCard';

interface Message {
  id: string;
  sender: 'user' | 'assistant';
  content: string;
  data?: any;
  timestamp: Date;
}

export const ChatAssistant: React.FC<{ currentRole: string }> = ({ currentRole }) => {
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      sender: 'assistant',
      content: "Hello! 👋 I am your Healthcare RAG Requirements & SDLC Assistant, powered entirely by your local Qwen 2.5:3b model.\n\nYou can chat with me naturally (e.g. ask questions, general discussions), or submit healthcare requirements and architectural queries for grounded RAG and multi-agent clinical analysis.",
      data: {
        mode: 'conversational',
        display_badge: 'Local Qwen · Conversational',
        use_rag: false
      },
      timestamp: new Date()
    }
  ]);

  const samplePrompts = [
    { label: "Casual: 'Hello!'", text: "hello" },
    { label: "Knowledge: 'What is RBAC?'", text: "What is RBAC?" },
    { label: "Requirement: 'Doctors access records'", text: "Doctors should only be able to access patient records for patients they are authorized to treat." },
    { label: "Security: 'EHR Security Requirements'", text: "What security requirements should an EHR have?" },
    { label: "SDLC: 'Which SDLC for medical device?'", text: "Which SDLC should we use for a highly regulated healthcare application with strict verification requirements?" },
    { label: "Quality: 'Ambiguity Check'", text: "Analyze this requirement for ambiguity: Doctors shall see patient charts quickly." }
  ];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (textToSend?: string) => {
    const query = textToSend || prompt;
    if (!query.trim() || loading) return;

    const userMsg: Message = {
      id: `usr-${Date.now()}`,
      sender: 'user',
      content: query,
      timestamp: new Date()
    };
    setMessages(prev => [...prev, userMsg]);
    setPrompt('');
    setLoading(true);

    // Build conversation history excluding the welcome message
    const conversationHistory = messages
      .filter(m => m.id !== 'welcome')
      .map(m => ({
        role: m.sender === 'user' ? 'user' : 'assistant',
        content: m.content
      }));

    try {
      const res = await sendChatPrompt(query, currentRole, conversationHistory);
      const assistantMsg: Message = {
        id: `asst-${Date.now()}`,
        sender: 'assistant',
        content: res.response,
        data: res,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, assistantMsg]);
    } catch (err: any) {
      const errorMsg: Message = {
        id: `err-${Date.now()}`,
        sender: 'assistant',
        content: `Error: ${err.message || 'Failed to communicate with local Ollama service. Ensure Ollama is running.'}`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const getModeBadgeStyle = (mode?: string) => {
    switch (mode) {
      case 'conversational':
        return 'text-slate-300 bg-slate-800/70 border-slate-700';
      case 'grounded_rag':
        return 'text-cyan-300 bg-cyan-950/70 border-cyan-800';
      case 'requirements_analysis':
        return 'text-emerald-300 bg-emerald-950/70 border-emerald-800';
      case 'security_analysis':
        return 'text-rose-300 bg-rose-950/70 border-rose-800';
      case 'privacy_analysis':
        return 'text-teal-300 bg-teal-950/70 border-teal-800';
      case 'sdlc_analysis':
        return 'text-indigo-300 bg-indigo-950/70 border-indigo-800';
      case 'quality_analysis':
        return 'text-amber-300 bg-amber-950/70 border-amber-800';
      case 'artifact_generation':
        return 'text-purple-300 bg-purple-950/70 border-purple-800';
      default:
        return 'text-cyan-300 bg-cyan-950/70 border-cyan-800';
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-3.5rem)] max-w-6xl mx-auto p-6 space-y-4">
      {/* Top Banner */}
      <div className="flex items-center justify-between px-4 py-2 bg-slate-900/60 rounded-xl border border-slate-800 text-xs">
        <div className="flex items-center gap-2 text-slate-300">
          <Cpu className="w-4 h-4 text-cyan-400" />
          <span>Local Engine: <strong className="text-white">qwen2.5:3b</strong> via Ollama</span>
          <span className="text-slate-500">•</span>
          <span>Role: <strong className="text-cyan-300">{currentRole}</strong></span>
        </div>
        <div className="flex items-center gap-2 text-[11px]">
          <span className="text-emerald-400 font-medium flex items-center gap-1">
            <Shield className="w-3 h-3" /> Adaptive Intent Router Active
          </span>
        </div>
      </div>

      {/* Messages Scroll Area */}
      <div className="flex-1 overflow-y-auto space-y-6 pr-2">
        {messages.map((m) => {
          const isUser = m.sender === 'user';
          const isConversational = m.data?.mode === 'conversational' || (!m.data?.use_rag && m.data?.mode !== 'sdlc_analysis');
          const badgeText = m.data?.display_badge || (isConversational ? 'Local Qwen · Conversational' : 'Local Qwen · Grounded RAG');
          const badgeStyle = getModeBadgeStyle(m.data?.mode);

          return (
            <div
              key={m.id}
              className={`flex flex-col ${isUser ? 'items-end' : 'items-start'}`}
            >
              <div
                className={`max-w-3xl rounded-2xl p-4 text-xs leading-relaxed space-y-3 ${
                  isUser
                    ? 'bg-cyan-600 text-white shadow-lg shadow-cyan-950 rounded-br-none'
                    : 'glass-panel border border-slate-800 text-slate-200 rounded-bl-none'
                }`}
              >
                {/* Header with Mode Indicator */}
                <div className="flex items-center justify-between gap-3 text-[10px] opacity-90 pb-1.5 border-b border-white/10">
                  <div className="flex items-center gap-2">
                    {isUser ? (
                      <span className="font-semibold uppercase tracking-wider">
                        You ({currentRole})
                      </span>
                    ) : (
                      <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full border text-[10px] font-medium ${badgeStyle}`}>
                        <span className="w-1.5 h-1.5 rounded-full bg-cyan-400"></span>
                        {badgeText}
                      </span>
                    )}
                  </div>
                  <span className="text-slate-400">{m.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                </div>

                {/* Narrative Content */}
                <div className="whitespace-pre-wrap leading-relaxed text-slate-100 font-sans">
                  {m.content}
                </div>

                {/* Structured AI Results: Display ONLY when NOT in pure casual chat */}
                {m.data && !isConversational && (
                  <div className="pt-3 space-y-4 border-t border-slate-800/80">
                    {/* Task Classification & Confidence */}
                    {m.data.task_classification && (
                      <div className="space-y-2">
                        <div className="flex items-center justify-between text-[11px]">
                          <span className="text-slate-400">Classified Task:</span>
                          <span className="font-mono text-cyan-300 bg-cyan-950/80 px-2 py-0.5 rounded border border-cyan-800 font-semibold text-[10px]">
                            {m.data.task_classification}
                          </span>
                        </div>
                        {m.data.confidence && (
                          <ConfidenceMeter confidence={m.data.confidence} />
                        )}
                      </div>
                    )}

                    {/* Extracted Structured Requirements Cards */}
                    {m.data.extracted_requirements && m.data.extracted_requirements.length > 0 && (
                      <div className="space-y-2">
                        <h4 className="text-[11px] font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                          <CheckCircle className="w-3.5 h-3.5 text-cyan-400" />
                          Extracted Requirements ({m.data.extracted_requirements.length})
                        </h4>
                        <div className="space-y-2">
                          {m.data.extracted_requirements.map((req: any, i: number) => (
                            <RequirementCard key={i} requirement={req} />
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Clarification Questions */}
                    {m.data.clarification_questions && m.data.clarification_questions.length > 0 && (
                      <div className="p-3 bg-amber-950/30 border border-amber-800/60 rounded-xl space-y-2">
                        <h4 className="text-[11px] font-semibold text-amber-300 flex items-center gap-1.5">
                          <HelpCircle className="w-3.5 h-3.5" />
                          Targeted Clarification Questions Needed
                        </h4>
                        <ul className="list-disc list-inside space-y-1 text-slate-300 text-[11px]">
                          {m.data.clarification_questions.map((q: string, i: number) => (
                            <li key={i}>{q}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Quality Warnings */}
                    {m.data.warnings && m.data.warnings.length > 0 && (
                      <div className="p-3 bg-rose-950/30 border border-rose-800/60 rounded-xl space-y-1">
                        <h4 className="text-[11px] font-semibold text-rose-300 flex items-center gap-1.5">
                          <AlertCircle className="w-3.5 h-3.5" />
                          Quality & Ambiguity Findings
                        </h4>
                        <ul className="list-disc list-inside space-y-0.5 text-slate-300 text-[11px]">
                          {m.data.warnings.map((w: string, i: number) => (
                            <li key={i}>{w}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Verified Citations */}
                    {m.data.citations && m.data.citations.length > 0 && (
                      <div className="space-y-2">
                        <h4 className="text-[11px] font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                          <BookOpen className="w-3.5 h-3.5 text-cyan-400" />
                          Verified Grounded Citations ({m.data.citations.length})
                        </h4>
                        <div className="space-y-1.5">
                          {m.data.citations.map((c: any, i: number) => (
                            <CitationBadge key={i} citation={c} />
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Suggested Follow-Ups */}
                    {m.data.suggested_follow_ups && m.data.suggested_follow_ups.length > 0 && (
                      <div className="pt-2">
                        <span className="text-[10px] text-slate-400 block mb-1.5">Suggested Next Queries:</span>
                        <div className="flex flex-wrap gap-1.5">
                          {m.data.suggested_follow_ups.map((s: string, i: number) => (
                            <button
                              key={i}
                              onClick={() => handleSend(s)}
                              className="text-[10px] px-2.5 py-1 rounded-full bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-slate-700 transition-colors cursor-pointer"
                            >
                              {s}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          );
        })}

        {loading && (
          <div className="flex items-center gap-3 text-xs text-cyan-400 p-4 glass-panel rounded-xl max-w-sm">
            <RefreshCw className="w-4 h-4 animate-spin" />
            <span>Local Qwen model reasoning...</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Prompts Pill Bar */}
      <div className="space-y-1.5">
        <span className="text-[10px] text-slate-400 font-medium">Quick Prompts (Casual vs Healthcare RAG):</span>
        <div className="flex gap-2 overflow-x-auto pb-1 text-xs">
          {samplePrompts.map((p, idx) => (
            <button
              key={idx}
              onClick={() => handleSend(p.text)}
              className="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 hover:border-slate-700 whitespace-nowrap text-[11px] shrink-0 transition-colors cursor-pointer"
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {/* Prominent Prompt Input Box */}
      <div className="relative">
        <textarea
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          placeholder="Ask a question or enter a requirement (e.g. 'hello', 'What is RBAC?', 'Doctors should only be able to access patient records...')"
          rows={3}
          className="w-full bg-slate-900/90 border border-slate-700 focus:border-cyan-500 rounded-2xl px-4 py-3 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-cyan-500 pr-24 resize-none transition-all shadow-inner"
        />
        <button
          onClick={() => handleSend()}
          disabled={!prompt.trim() || loading}
          className={`absolute right-3 bottom-4 px-4 py-2 rounded-xl text-xs font-semibold flex items-center gap-1.5 shadow-lg transition-all cursor-pointer ${
            prompt.trim() && !loading
              ? 'bg-gradient-to-r from-cyan-600 to-blue-600 text-white hover:from-cyan-500 hover:to-blue-500 shadow-cyan-950'
              : 'bg-slate-800 text-slate-500 cursor-not-allowed border border-slate-700'
          }`}
        >
          <span>Send</span>
          <Send className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  );
};
