import React, { useState, useRef, useEffect } from 'react';
import { Send, Sparkles, MessageSquare, Bot, User, ArrowRight } from 'lucide-react';
import { apiClient } from '../services/api.ts';
import type { ChatMessage } from '../types/index.ts';
import './RecruiterChat.css';

const PROMPTS = [
  'Who is the strongest React developer?',
  'Compare candidates for Python skill',
  'Any system design concerns?',
  'List candidates with DB experience',
];

export const RecruiterChat: React.FC = () => {
  const [msgs, setMsgs] = useState<ChatMessage[]>([{
    id: 'welcome', role: 'assistant',
    content: "Hello! I'm your RAG Hiring Assistant. Ask me anything about your evaluated candidates — I'll search stored analyses and formulate a grounded answer.",
    timestamp: new Date(),
  }]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [retrieved, setRetrieved] = useState<string[]>([]);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [msgs, loading]);

  const ask = async (q: string) => {
    if (!q.trim() || loading) return;
    const userMsg: ChatMessage = { id: Date.now().toString(), role: 'user', content: q.trim(), timestamp: new Date() };
    setMsgs(p => [...p, userMsg]);
    setInput('');
    setLoading(true);
    setRetrieved([]);
    try {
      const res = await apiClient.post('/api/chat', { message: userMsg.content });
      setMsgs(p => [...p, { id: (Date.now()+1).toString(), role: 'assistant', content: res.data.response, timestamp: new Date() }]);
      if (res.data.retrieved_candidates?.length) setRetrieved(res.data.retrieved_candidates);
    } catch {
      setMsgs(p => [...p, { id: (Date.now()+1).toString(), role: 'assistant', content: 'Sorry, an error occurred. Make sure you have evaluated at least one resume.', timestamp: new Date() }]);
    } finally { setLoading(false); }
  };

  return (
    <div className="chat-layout anim-fade-in">
      {/* ── Sidebar ── */}
      <div className="chat-sidebar">
        <div className="glass chat-sidebar-card">
          <div className="chat-sidebar-header">
            <Sparkles style={{ width: 16, height: 16, color: 'var(--violet)' }} />
            <h3>Quick Queries</h3>
          </div>
          <p className="chat-sidebar-hint">
            Click a query to run a semantic search across your candidate database.
          </p>
          <div className="prompt-list">
            {PROMPTS.map((p, i) => (
              <button key={i} onClick={() => ask(p)} disabled={loading} className="prompt-btn">
                <span className="line-clamp-2">{p}</span>
                <ArrowRight className="prompt-arrow" style={{ width: 14, height: 14 }} />
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* ── Chat ── */}
      <div className="glass chat-panel">
        {/* Header */}
        <div className="chat-header">
          <div className="icon-box icon-box-md" style={{ background: 'var(--violet-dim)', color: 'var(--violet)' }}>
            <MessageSquare style={{ width: 18, height: 18 }} />
          </div>
          <div className="chat-header-text">
            <p className="chat-header-title">
              RAG Assistant
              <span className="ai-badge">
                <Sparkles style={{ width: 8, height: 8 }} /> AI
              </span>
            </p>
            <p className="chat-header-sub">Semantic search across candidate evaluations</p>
          </div>
        </div>

        {/* Messages */}
        <div className="chat-messages">
          {msgs.map(m => {
            const isUser = m.role === 'user';
            return (
              <div key={m.id} className={`chat-msg anim-fade-in ${isUser ? 'user' : 'assistant'}`}>
                <div className={`msg-avatar ${isUser ? 'avatar-user' : 'avatar-bot'}`}>
                  {isUser
                    ? <User style={{ width: 16, height: 16 }} />
                    : <Bot style={{ width: 16, height: 16 }} />}
                </div>
                <div className={`msg-bubble ${isUser ? 'msg-user' : 'msg-assistant'}`}>
                  <div style={{ whiteSpace: 'pre-wrap' }}>{m.content}</div>
                </div>
              </div>
            );
          })}

          {loading && (
            <div className="chat-msg assistant anim-fade-in">
              <div className="msg-avatar avatar-bot">
                <Bot style={{ width: 16, height: 16 }} />
              </div>
              <div className="typing-indicator">
                <span className="typing-text">Thinking</span>
                <span className="typing-dots">
                  <span className="dot" style={{ animationDelay: '0s' }} />
                  <span className="dot" style={{ animationDelay: '0.15s' }} />
                  <span className="dot" style={{ animationDelay: '0.3s' }} />
                </span>
              </div>
            </div>
          )}

          {!loading && retrieved.length > 0 && (
            <div className="retrieved-bar anim-fade-in">
              <span className="retrieved-label">Retrieved:</span>
              {retrieved.map((n, i) => (
                <span key={i} className="tag tag-violet">{n}</span>
              ))}
            </div>
          )}

          <div ref={endRef} />
        </div>

        {/* Input */}
        <form onSubmit={e => { e.preventDefault(); ask(input); }} className="chat-input-bar">
          <input type="text" value={input} onChange={e => setInput(e.target.value)} disabled={loading}
            placeholder="Ask about candidates…"
            className="input chat-input" />
          <button type="submit" disabled={loading || !input.trim()} className="btn-primary send-btn">
            <Send style={{ width: 16, height: 16 }} />
            <span className="send-label">Send</span>
          </button>
        </form>
      </div>
    </div>
  );
};
