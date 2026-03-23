import React, { useState } from 'react';
import { AlertTriangle, CheckCircle2, XCircle, ChevronDown, ChevronUp, ArrowRight } from 'lucide-react';
import { Button } from '@/components/ui/button';

const severityIcon = {
  high: <XCircle className="w-4 h-4 text-red-500 shrink-0" />,
  medium: <AlertTriangle className="w-4 h-4 text-amber-500 shrink-0" />,
  low: <CheckCircle2 className="w-4 h-4 text-blue-500 shrink-0" />,
};

const scoreColor = (score) => {
  if (score >= 80) return 'text-emerald-500';
  if (score >= 60) return 'text-amber-500';
  return 'text-red-500';
};

export const QualityReport = ({ audit, onAcceptSuggestion, onDismissIssue }) => {
  const [expanded, setExpanded] = useState(true);

  if (!audit) return null;

  const { score, issues = [], edges = [] } = audit;

  return (
    <div className="border border-border rounded-lg overflow-hidden">
      {/* Header */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between px-4 py-3 bg-secondary/30 hover:bg-secondary/50 transition-colors"
      >
        <div className="flex items-center gap-3">
          <span className={`text-2xl font-bold ${scoreColor(score)}`}>{score}</span>
          <span className="text-sm font-medium text-foreground">Quality Score</span>
          <span className="text-xs text-muted-foreground">
            {issues.length} issue{issues.length !== 1 ? 's' : ''} · {edges.length} relationship{edges.length !== 1 ? 's' : ''}
          </span>
        </div>
        {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
      </button>

      {expanded && (
        <div className="px-4 py-3 space-y-3">
          {/* Issues */}
          {issues.length > 0 && (
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground mb-2">Issues</p>
              <div className="space-y-2">
                {issues.map((issue, idx) => (
                  <div key={idx} className="flex items-start gap-3 p-3 rounded-md bg-secondary/20 border border-border">
                    {severityIcon[issue.severity] || severityIcon.low}
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-foreground">{issue.description}</p>
                      {issue.suggestion && (
                        <p className="text-xs text-muted-foreground mt-1">
                          <span className="font-medium">Fix:</span> {issue.suggestion}
                        </p>
                      )}
                    </div>
                    <div className="flex gap-1 shrink-0">
                      {onAcceptSuggestion && (
                        <Button size="sm" variant="ghost" className="h-7 text-xs" onClick={() => onAcceptSuggestion(issue, idx)}>
                          Accept
                        </Button>
                      )}
                      {onDismissIssue && (
                        <Button size="sm" variant="ghost" className="h-7 text-xs text-muted-foreground" onClick={() => onDismissIssue(idx)}>
                          Dismiss
                        </Button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Relationships */}
          {edges.length > 0 && (
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground mb-2">Relationships</p>
              <div className="flex flex-wrap gap-2">
                {edges.map((edge, idx) => (
                  <div key={idx} className="flex items-center gap-1.5 text-xs px-2.5 py-1.5 rounded-full bg-primary/10 text-primary border border-primary/20">
                    <span className="font-mono font-medium">{edge.source}</span>
                    <ArrowRight className="w-3 h-3" />
                    <span className="font-mono font-medium">{edge.target}</span>
                    <span className="text-primary/60">({edge.label})</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {issues.length === 0 && (
            <div className="flex items-center gap-2 text-sm text-emerald-500">
              <CheckCircle2 className="w-4 h-4" />
              <span>No issues found — canvas looks great!</span>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
