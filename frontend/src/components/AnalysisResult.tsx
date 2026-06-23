import React, { useEffect, useState } from 'react';
import { Award, CheckCircle, AlertTriangle, HelpCircle, ArrowLeft, Copy, Check, FileText, TrendingUp } from 'lucide-react';
import './AnalysisResult.css';

interface Props {
  result: {
    id: string;
    candidate_name: string;
    match_score: number;
    reasoning: string;
    strengths: string[];
    concerns: string[];
    interview_questions: string[];
    created_at: string;
  };
  onBack: () => void;
}

export const AnalysisResult: React.FC<Props> = ({ result, onBack }) => {
  const { candidate_name, match_score, reasoning, strengths, concerns, interview_questions } = result;
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);
  const [animatedScore, setAnimatedScore] = useState(0);

  useEffect(() => {
    let start = 0;
    const duration = 1200;
    const step = Math.ceil(match_score / (duration / 16));
    const timer = setInterval(() => {
      start = Math.min(start + step, match_score);
      setAnimatedScore(start);
      if (start >= match_score) clearInterval(timer);
    }, 16);
    return () => clearInterval(timer);
  }, [match_score]);

  const copy = (text: string, idx: number) => {
    navigator.clipboard.writeText(text);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 1500);
  };

  const tier = match_score >= 75 ? 'strong' : match_score >= 50 ? 'potential' : 'review';
  const tierLabel = tier === 'strong' ? 'Strong Match' : tier === 'potential' ? 'Potential Match' : 'Needs Review';
  const R = 52, C = 2 * Math.PI * R;
  const offset = C - (animatedScore / 100) * C;

  return (
    <div className="analysis-page">
      {/* Gradient bar */}
      <div className="accent-bar" />

      {/* Back */}
      <div className="analysis-topbar">
        <button onClick={onBack} className="back-btn">
          <ArrowLeft style={{ width: 16, height: 16 }} />
          Back
        </button>
        <span className="analysis-id">{result.id}</span>
      </div>

      {/* Score + Reasoning grid */}
      <div className="analysis-grid anim-slide-up">
        {/* Score card */}
        <div className={`glass score-card score-${tier}`}>
          <div className={`icon-box icon-box-lg score-icon ${tier}`}>
            <Award style={{ width: 24, height: 24 }} />
          </div>
          <div className="score-name">
            <h2 className="truncate">{candidate_name}</h2>
            <p>Candidate Profile</p>
          </div>

          {/* Ring */}
          <div className="score-ring-wrap">
            <svg className="score-ring" viewBox="0 0 120 120">
              <circle cx="60" cy="60" r={R} strokeWidth="7" fill="none" className="ring-bg" />
              <circle cx="60" cy="60" r={R} strokeWidth="7" fill="none"
                className={`ring-fill ring-${tier}`}
                strokeLinecap="round"
                strokeDasharray={C}
                strokeDashoffset={offset}
                style={{ transition: 'stroke-dashoffset 0.05s linear' }}
              />
            </svg>
            <div className="score-value">
              <span className={`score-number score-${tier}`}>{animatedScore}%</span>
              <span className="score-label">Score</span>
            </div>
          </div>

          <span className={`tag tag-${tier === 'strong' ? 'emerald' : tier === 'potential' ? 'amber' : 'rose'}`}>
            {tierLabel}
          </span>
        </div>

        {/* Reasoning */}
        <div className="glass reasoning-card">
          <div className="section-header">
            <div className="icon-box icon-box-md" style={{ background: 'var(--violet-dim)', color: 'var(--violet)' }}>
              <FileText style={{ width: 18, height: 18 }} />
            </div>
            <h3>AI Reasoning</h3>
          </div>
          <p className="reasoning-text">{reasoning}</p>
        </div>
      </div>

      {/* Strengths & Concerns */}
      <div className="sc-grid">
        <div className="glass sc-card anim-fade-in" style={{ animationDelay: '0.1s' }}>
          <div className="sc-header sc-strengths">
            <div className="icon-box icon-box-sm" style={{ background: 'var(--emerald-dim)', color: 'var(--emerald)' }}>
              <CheckCircle style={{ width: 16, height: 16 }} />
            </div>
            <h3 style={{ color: 'var(--emerald)' }}>Strengths</h3>
            <span className="sc-count">{strengths.length}</span>
          </div>
          <ul className="sc-list stagger">
            {strengths.map((s, i) => (
              <li key={i} className="sc-item anim-slide-right">
                <span className="sc-icon" style={{ background: 'var(--emerald-dim)', color: 'var(--emerald)' }}>
                  <TrendingUp style={{ width: 12, height: 12 }} />
                </span>
                <span>{s}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="glass sc-card anim-fade-in" style={{ animationDelay: '0.15s' }}>
          <div className="sc-header sc-concerns">
            <div className="icon-box icon-box-sm" style={{ background: 'var(--amber-dim)', color: 'var(--amber)' }}>
              <AlertTriangle style={{ width: 16, height: 16 }} />
            </div>
            <h3 style={{ color: 'var(--amber)' }}>Concerns</h3>
            <span className="sc-count">{concerns.length}</span>
          </div>
          <ul className="sc-list stagger">
            {concerns.map((c, i) => (
              <li key={i} className="sc-item anim-slide-right">
                <span className="sc-icon" style={{ background: 'var(--amber-dim)', color: 'var(--amber)' }}>
                  <AlertTriangle style={{ width: 12, height: 12 }} />
                </span>
                <span>{c}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Interview Questions */}
      <div className="glass iq-card anim-fade-in" style={{ animationDelay: '0.2s' }}>
        <div className="section-header">
          <div className="icon-box icon-box-md" style={{ background: 'var(--magenta-dim)', color: 'var(--magenta)' }}>
            <HelpCircle style={{ width: 18, height: 18 }} />
          </div>
          <h3 style={{ color: 'var(--magenta)' }}>Interview Questions</h3>
          <span className="sc-count">{interview_questions.length}</span>
        </div>
        <div className="iq-list stagger">
          {interview_questions.map((q, i) => (
            <div key={i} className="iq-item anim-slide-right">
              <div className="iq-content">
                <span className="iq-badge">Q{i + 1}</span>
                <p>{q}</p>
              </div>
              <button onClick={() => copy(q, i)} className="iq-copy" title="Copy">
                {copiedIdx === i
                  ? <Check style={{ width: 14, height: 14, color: 'var(--emerald)' }} />
                  : <Copy style={{ width: 14, height: 14 }} />}
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
