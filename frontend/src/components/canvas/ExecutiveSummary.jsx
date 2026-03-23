import React, { useEffect, useRef } from 'react';
import { FileText, AlertTriangle, CheckCircle2, Target, TrendingUp, BarChart3 } from 'lucide-react';

const severityColor = {
  high: 'text-red-500 bg-red-500/10 border-red-500/20',
  medium: 'text-amber-500 bg-amber-500/10 border-amber-500/20',
  low: 'text-blue-500 bg-blue-500/10 border-blue-500/20',
};

const priorityColor = {
  immediate: 'bg-red-500/10 text-red-500',
  'short-term': 'bg-amber-500/10 text-amber-500',
  'long-term': 'bg-blue-500/10 text-blue-500',
};

export const ExecutiveSummary = ({ summary, onClose }) => {
  const closeRef = useRef(null);

  // Focus trap: auto-focus close button, close on Escape
  useEffect(() => {
    if (summary && closeRef.current) closeRef.current.focus();
    const handleKey = (e) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', handleKey);
    return () => document.removeEventListener('keydown', handleKey);
  }, [summary, onClose]);

  if (!summary) return null;

  return (
    <div className="fixed inset-0 z-50 bg-background/80 backdrop-blur-sm flex items-center justify-center p-4" role="dialog" aria-modal="true" aria-label="Executive Summary">
      <div className="bg-card border border-border rounded-xl shadow-xl max-w-3xl w-full max-h-[90vh] overflow-auto">
        <div className="p-6">
          {/* Header */}
          <div className="flex items-start justify-between mb-6">
            <div>
              <h2 className="text-xl font-bold">{summary.title}</h2>
              <p className="text-sm text-muted-foreground mt-1">{summary.overview}</p>
            </div>
            <button ref={closeRef} onClick={onClose} aria-label="Close summary" className="text-muted-foreground hover:text-foreground text-lg px-2">
              &times;
            </button>
          </div>

          {/* Key Findings */}
          {summary.key_findings?.length > 0 && (
            <div className="mb-6">
              <div className="flex items-center gap-2 mb-3">
                <Target className="w-4 h-4 text-primary" />
                <h3 className="font-bold text-sm uppercase tracking-wide">Key Findings</h3>
              </div>
              <div className="space-y-2">
                {summary.key_findings.map((finding, idx) => (
                  <div key={idx} className="flex items-start gap-3 p-3 rounded-lg bg-secondary/30">
                    <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                    <p className="text-sm">{finding}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Risks */}
          {summary.risks?.length > 0 && (
            <div className="mb-6">
              <div className="flex items-center gap-2 mb-3">
                <AlertTriangle className="w-4 h-4 text-amber-500" />
                <h3 className="font-bold text-sm uppercase tracking-wide">Risks</h3>
              </div>
              <div className="space-y-2">
                {summary.risks.map((risk, idx) => (
                  <div key={idx} className={`p-3 rounded-lg border ${severityColor[risk.severity] || severityColor.medium}`}>
                    <div className="flex items-center justify-between mb-1">
                      <p className="text-sm font-medium">{risk.risk}</p>
                      <span className="text-[10px] font-bold uppercase">{risk.severity}</span>
                    </div>
                    {risk.mitigation && (
                      <p className="text-xs opacity-80">Mitigation: {risk.mitigation}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Recommendations */}
          {summary.recommendations?.length > 0 && (
            <div className="mb-6">
              <div className="flex items-center gap-2 mb-3">
                <TrendingUp className="w-4 h-4 text-primary" />
                <h3 className="font-bold text-sm uppercase tracking-wide">Recommendations</h3>
              </div>
              <div className="space-y-2">
                {summary.recommendations.map((rec, idx) => (
                  <div key={idx} className="p-3 rounded-lg bg-secondary/30 border border-border">
                    <div className="flex items-center justify-between mb-1">
                      <p className="text-sm font-medium">{rec.action}</p>
                      <span className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded-full ${priorityColor[rec.priority] || ''}`}>
                        {rec.priority}
                      </span>
                    </div>
                    {rec.rationale && (
                      <p className="text-xs text-muted-foreground">{rec.rationale}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Metrics */}
          {summary.metrics_to_track?.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-3">
                <BarChart3 className="w-4 h-4 text-primary" />
                <h3 className="font-bold text-sm uppercase tracking-wide">Metrics to Track</h3>
              </div>
              <div className="flex flex-wrap gap-2">
                {summary.metrics_to_track.map((metric, idx) => (
                  <span key={idx} className="text-xs px-3 py-1.5 rounded-full bg-primary/10 text-primary border border-primary/20">
                    {metric}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
