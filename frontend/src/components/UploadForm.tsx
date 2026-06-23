import React, { useState, useRef } from 'react';
import { Upload, Sparkles, AlertCircle, FileText, CheckCircle2, ArrowRight } from 'lucide-react';
import { apiClient } from '../services/api.ts';
import './UploadForm.css';

interface Props { onAnalysisComplete: (r: any) => void; }

const STEPS = ['Upload', 'Parse', 'Analyze', 'Embed'];
const ACCEPTED_FORMATS = '.pdf,.docx,.doc,.png,.jpg,.jpeg,.gif,.bmp,.tiff';

export const UploadForm: React.FC<Props> = ({ onAnalysisComplete }) => {
  const [jd, setJd] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const ref = useRef<HTMLInputElement>(null);

  const isImageFile = (f: File): boolean => f.type.startsWith('image/');
  const isPdfFile = (f: File): boolean => f.type === 'application/pdf';
  const isDocxFile = (f: File): boolean => 
    f.type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' ||
    f.type === 'application/msword' ||
    f.name.toLowerCase().endsWith('.docx') ||
    f.name.toLowerCase().endsWith('.doc');

  const getFileTypeLabel = (f: File): string => {
    if (isImageFile(f)) return 'Image';
    if (isPdfFile(f)) return 'PDF';
    if (isDocxFile(f)) return 'Word Document';
    return 'Document';
  };

  const pick = (f: File) => {
    if (isImageFile(f) || isPdfFile(f) || isDocxFile(f)) {
      setFile(f);
      setError(null);
    } else {
      setError('Only PDF, Word documents (.docx, .doc), and images (PNG, JPG, GIF, BMP, TIFF) are accepted.');
    }
  };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return setError('Upload a resume file first (PDF, Word, or image).');
    if (!jd.trim()) return setError('Paste a job description.');
    setLoading(true);
    setError(null);
    setStep(0);

    const fd = new FormData();
    fd.append('file', file);
    fd.append('job_description', jd);

    try {
      setTimeout(() => setStep(1), 1000);
      setTimeout(() => setStep(2), 2800);
      setTimeout(() => setStep(3), 5500);
      const res = await apiClient.post('/api/analyze', fd, { headers: { 'Content-Type': 'multipart/form-data' } });
      onAnalysisComplete(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Analysis failed. Please try again.');
    } finally {
      setLoading(false);
      setStep(0);
    }
  };

  return (
    <div className="upload-page">
      {/* Decorative blobs */}
      <div className="upload-blobs">
        <div className="gradient-blob blob-1" />
        <div className="gradient-blob blob-2" />
      </div>

      {/* ── Hero ── */}
      <div className="upload-hero anim-slide-up">
        <span className="tag tag-violet upload-badge">
          <Sparkles style={{ width: 14, height: 14 }} />
          AI-Powered Matching
        </span>
        <h1 className="upload-title">
          Screen Candidates with<br />
          <span className="gradient-text">AI Precision</span>
        </h1>
        <p className="upload-subtitle">
          Upload a resume (PDF, Word, or image) and paste the target job description to get an instant AI suitability analysis.
        </p>
      </div>

      {/* ── Form ── */}
      <form onSubmit={submit} className="upload-form anim-fade-in" style={{ animationDelay: '0.15s' }}>
        <div className="upload-grid">
          {/* Drop zone */}
          <div className="upload-field">
            <label className="field-label">
              <FileText style={{ width: 14, height: 14, color: 'var(--violet)' }} />
              Resume File
            </label>
            <div
              onDragOver={e => { e.preventDefault(); setDragOver(true); }}
              onDragLeave={() => setDragOver(false)}
              onDrop={e => { e.preventDefault(); setDragOver(false); if (e.dataTransfer.files[0]) pick(e.dataTransfer.files[0]); }}
              onClick={() => ref.current?.click()}
              className={`dropzone ${dragOver ? 'drag-over' : ''} ${file ? 'has-file' : ''}`}
            >
              <input 
                ref={ref}
                type="file"
                accept={ACCEPTED_FORMATS}
                style={{ display: 'none' }}
                onChange={e => { if (e.target.files?.[0]) pick(e.target.files[0]); }}
              />
              <div className="dropzone-shimmer" />

              {file ? (
                <div className="dropzone-content anim-fade-in">
                  <div className="dropzone-icon success">
                    <CheckCircle2 style={{ width: 28, height: 28 }} />
                  </div>
                  <p className="dropzone-filename truncate">{file.name}</p>
                  <p className="dropzone-filesize">
                    {(file.size / (1024*1024)).toFixed(2)} MB · {getFileTypeLabel(file)}
                  </p>
                  <span className="tag tag-violet" style={{ marginTop: 4 }}>Change file</span>
                </div>
              ) : (
                <div className="dropzone-content">
                  <div className="dropzone-icon">
                    <Upload style={{ width: 28, height: 28 }} />
                  </div>
                  <p className="dropzone-title">Drag & drop your resume</p>
                  <p className="dropzone-hint">or click to browse · PDF, Word, or Image</p>
                  <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '8px' }}>
                    Supported: .pdf, .docx, .doc, .png, .jpg, .jpeg, .gif, .bmp, .tiff
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* JD textarea */}
          <div className="upload-field">
            <label className="field-label">
              <FileText style={{ width: 14, height: 14, color: 'var(--cyan)' }} />
              Job Description
            </label>
            <textarea
              value={jd}
              onChange={e => setJd(e.target.value)}
              placeholder="Paste the key responsibilities, requirements, and tech stack here..."
              className="textarea jd-textarea"
            />
          </div>
        </div>

        {/* Step progress */}
        {loading && (
          <div className="glass step-progress anim-fade-in">
            <div className="step-track">
              {STEPS.map((s, i) => (
                <React.Fragment key={i}>
                  <div className="step-item">
                    <div className={`step-circle ${i < step ? 'done' : i === step ? 'active' : ''}`}>
                      {i < step ? '✓' : i + 1}
                    </div>
                    <span className={`step-label ${i <= step ? 'visible' : ''}`}>{s}</span>
                  </div>
                  {i < STEPS.length - 1 && (
                    <div className={`step-line ${i < step ? 'filled' : ''}`} />
                  )}
                </React.Fragment>
              ))}
            </div>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="error-bar anim-fade-in">
            <AlertCircle style={{ width: 18, height: 18, flexShrink: 0 }} />
            <span>{error}</span>
          </div>
        )}

        {/* Submit */}
        <button type="submit" disabled={loading || !file || !jd.trim()} className="btn-primary submit-btn">
          <span className="submit-shimmer" />
          {loading ? (
            <>
              <span className="spinner" />
              <span>Analyzing…</span>
            </>
          ) : (
            <>
              <Sparkles style={{ width: 18, height: 18 }} />
              <span>Analyze Suitability</span>
              <ArrowRight className="submit-arrow" style={{ width: 16, height: 16 }} />
            </>
          )}
        </button>
      </form>
    </div>
  );
};
