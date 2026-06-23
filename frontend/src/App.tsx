import { useState } from 'react';
import './App.css';
import { FileUp, Users, MessageSquareCode, Sparkles, Zap, Menu, X } from 'lucide-react';
import { UploadForm } from './components/UploadForm';
import { AnalysisResult } from './components/AnalysisResult';
import { HistoryDashboard } from './components/HistoryDashboard';
import { RecruiterChat } from './components/RecruiterChat';

type Tab = 'upload' | 'history' | 'chat';

const tabs: { id: Tab; label: string; sub: string; Icon: typeof FileUp }[] = [
  { id: 'upload',  label: 'Analyze',    sub: 'Upload & Match',  Icon: FileUp },
  { id: 'history', label: 'Candidates', sub: 'View History',    Icon: Users },
  { id: 'chat',    label: 'AI Chat',    sub: 'RAG Assistant',   Icon: MessageSquareCode },
];

export default function App() {
  const [activeTab, setActiveTab] = useState<Tab>('upload');
  const [analysis, setAnalysis] = useState<any | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const go = (tab: Tab) => {
    setActiveTab(tab);
    setSidebarOpen(false);
    if (tab !== 'upload') setAnalysis(null);
  };

  const currentTab = tabs.find(t => t.id === activeTab)!;

  return (
    <div className="app-layout">
      {/* Aurora background */}
      <div className="bg-aurora" />

      {/* Mobile overlay */}
      {sidebarOpen && (
        <div className="mobile-overlay" onClick={() => setSidebarOpen(false)} />
      )}

      {/* ═══ Sidebar ═══ */}
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        {/* Logo */}
        <div className="sidebar-logo">
          <div className="sidebar-logo-icon">
            <div className="logo-box">
              <Sparkles />
            </div>
            <div className="status-dot" />
          </div>
          <div className="sidebar-logo-text">
            <h2>HiringFilter</h2>
            <span>AI Recruitment</span>
          </div>
          <button className="sidebar-close" onClick={() => setSidebarOpen(false)}>
            <X style={{ width: 18, height: 18 }} />
          </button>
        </div>

        {/* Navigation */}
        <nav className="sidebar-nav">
          <div className="sidebar-nav-label">Navigation</div>
          {tabs.map(({ id, label, sub, Icon }) => (
            <button
              key={id}
              onClick={() => go(id)}
              className={`nav-item ${activeTab === id ? 'active' : ''}`}
            >
              <span className="nav-indicator" />
              <span className="nav-icon-box">
                <Icon />
              </span>
              <span style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', lineHeight: 1.3 }}>
                <span className="nav-label">{label}</span>
                <span className="nav-sublabel">{sub}</span>
              </span>
            </button>
          ))}
        </nav>

        {/* Footer */}
        <div className="sidebar-footer">
          <div className="sidebar-status">
            <span className="status-ping">
              <span className="ping-ring" />
              <span className="ping-dot" />
            </span>
            <span>All Systems Online</span>
          </div>
          <p className="sidebar-version">v1.0 · pgvector · RAG</p>
        </div>
      </aside>

      {/* ═══ Main ═══ */}
      <main className="main-area">
        {/* Header */}
        <header className="app-header">
          <div className="header-left">
            <button className="menu-btn" onClick={() => setSidebarOpen(true)}>
              <Menu />
            </button>
            <div className="header-tab-badge">
              <div className="badge-icon">
                <Zap />
              </div>
              <div>
                <div className="header-tab-label">{currentTab.label}</div>
                <div className="header-tab-sub">{currentTab.sub}</div>
              </div>
            </div>
          </div>
          <div className="header-right">
            <div className="header-connected">
              <span className="dot" />
              Connected
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="content-area">
          <div className="content-wrapper">
            <div className="page-transition" key={activeTab}>
              {activeTab === 'upload' && (
                analysis
                  ? <AnalysisResult result={analysis} onBack={() => setAnalysis(null)} />
                  : <UploadForm onAnalysisComplete={setAnalysis} />
              )}
              {activeTab === 'history' && <HistoryDashboard />}
              {activeTab === 'chat' && <RecruiterChat />}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
