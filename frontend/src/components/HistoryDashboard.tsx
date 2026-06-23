import React, { useState, useEffect, useCallback } from 'react';
import { Search, SlidersHorizontal, Trash2, Eye, Award, X, RefreshCw, Calendar, ChevronLeft, ChevronRight } from 'lucide-react';
import { apiClient } from '../services/api.ts';
import { AnalysisResult } from './AnalysisResult';
import './HistoryDashboard.css';

export const HistoryDashboard: React.FC = () => {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState('');
  const [minScore, setMinScore] = useState<number | ''>('');
  const [sortBy, setSortBy] = useState('date_desc');
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);
  const [selected, setSelected] = useState<any | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params: any = { page, limit: 10, sort_by: sortBy };
      if (search.trim()) params.search = search;
      if (minScore !== '') params.min_score = minScore;
      const res = await apiClient.get('/api/analyses', { params });
      setItems(res.data.items);
      setTotalPages(res.data.total_pages);
      setTotal(res.data.total_items ?? res.data.items.length);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }, [page, sortBy, search, minScore]);

  useEffect(() => { load(); }, [load]);

  const del = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!confirm('Delete this evaluation?')) return;
    try { await apiClient.delete(`/api/analyses/${id}`); load(); }
    catch (e) { console.error(e); }
  };

  const scoreTier = (s: number) => s >= 75 ? 'strong' : s >= 50 ? 'potential' : 'review';
  const fmtDate = (d: string) => new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });

  return (
    <div className="history-page">
      {/* Header */}
      <div className="history-header anim-fade-in">
        <div>
          <h1>Candidate Hub</h1>
          <p>{total} evaluation{total !== 1 ? 's' : ''} stored</p>
        </div>
        <button onClick={load} className="btn-ghost">
          <RefreshCw style={{ width: 14, height: 14, ...(loading ? { animation: 'spin 1s linear infinite' } : {}) }} />
          Refresh
        </button>
      </div>

      {/* Filters */}
      <div className="glass history-filters anim-fade-in" style={{ animationDelay: '0.05s' }}>
        <div className="filters-grid">
          <div className="filter-search">
            <Search style={{ width: 16, height: 16, position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input type="text" placeholder="Search candidates…" value={search}
              onChange={e => { setSearch(e.target.value); setPage(1); }}
              className="input" style={{ paddingLeft: 40 }} />
          </div>
          <div className="filter-item" style={{ position: 'relative' }}>
            <SlidersHorizontal style={{ width: 16, height: 16, position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)', pointerEvents: 'none', zIndex: 1 }} />
            <select value={minScore}
              onChange={e => { setMinScore(e.target.value === '' ? '' : Number(e.target.value)); setPage(1); }}
              className="select-input" style={{ paddingLeft: 40 }}>
              <option value="">All Scores</option>
              <option value="75">Strong (75%+)</option>
              <option value="50">Potential (50%+)</option>
            </select>
          </div>
          <select value={sortBy}
            onChange={e => { setSortBy(e.target.value); setPage(1); }}
            className="select-input">
            <option value="date_desc">Newest</option>
            <option value="date_asc">Oldest</option>
            <option value="score_desc">Highest Score</option>
            <option value="score_asc">Lowest Score</option>
          </select>
        </div>
      </div>

      {/* List */}
      {loading && items.length === 0 ? (
        <div className="skeleton-list">
          {[1,2,3].map(n => <div key={n} className="glass skeleton-row"><div className="shimmer" style={{ position: 'absolute', inset: 0 }} /></div>)}
        </div>
      ) : items.length === 0 ? (
        <div className="glass empty-state anim-fade-in">
          <Award style={{ width: 40, height: 40, color: 'var(--text-dim)' }} />
          <p className="empty-title">No evaluations found</p>
          <p className="empty-hint">Adjust filters or run a new analysis.</p>
        </div>
      ) : (
        <div className="history-list">
          {items.map((a, idx) => {
            const tier = scoreTier(a.match_score);
            return (
              <div key={a.id} onClick={() => setSelected(a)}
                className={`glass history-row anim-fade-in`}
                style={{ animationDelay: `${idx * 0.04}s` }}>
                <div className="row-left">
                  <div className={`score-badge score-${tier}`}>
                    {a.match_score}%
                  </div>
                  <div className="row-info">
                    <h3 className="truncate">{a.candidate_name}</h3>
                    <div className="row-meta">
                      <Calendar style={{ width: 12, height: 12, flexShrink: 0 }} />
                      <span>{fmtDate(a.created_at)}</span>
                      <span className="meta-dot" />
                      <span className="truncate" style={{ maxWidth: 250 }}>{a.reasoning}</span>
                    </div>
                  </div>
                </div>
                <div className="row-actions">
                  <button onClick={e => { e.stopPropagation(); setSelected(a); }} className="row-action-btn" title="View">
                    <Eye style={{ width: 16, height: 16 }} />
                  </button>
                  <button onClick={e => del(a.id, e)} className="row-action-btn delete" title="Delete">
                    <Trash2 style={{ width: 16, height: 16 }} />
                  </button>
                </div>
              </div>
            );
          })}

          {totalPages > 1 && (
            <div className="pagination">
              <button disabled={page === 1} onClick={() => setPage(p => p - 1)} className="btn-ghost page-btn">
                <ChevronLeft style={{ width: 16, height: 16 }} />
              </button>
              <span className="page-info tabular-nums">{page} / {totalPages}</span>
              <button disabled={page === totalPages} onClick={() => setPage(p => p + 1)} className="btn-ghost page-btn">
                <ChevronRight style={{ width: 16, height: 16 }} />
              </button>
            </div>
          )}
        </div>
      )}

      {/* Modal */}
      {selected && (
        <div className="modal-overlay anim-fade-in" onClick={() => setSelected(null)}>
          <div className="modal-content glass" onClick={e => e.stopPropagation()}>
            <button onClick={() => setSelected(null)} className="modal-close">
              <X style={{ width: 16, height: 16 }} />
            </button>
            <AnalysisResult result={selected} onBack={() => setSelected(null)} />
          </div>
        </div>
      )}
    </div>
  );
};
