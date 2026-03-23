import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { AppHeader } from '@/components/AppHeader';
import { CanvasFooter } from '@/components/CanvasFooter';
import { SectionHeader } from '@/components/canvas/SectionHeader';
import { QuestionCard } from '@/components/canvas/QuestionCard';
import { useCollaborativeCanvas } from '@/hooks/useCollaborativeCanvas';
import { Zap, Sparkles, Users, Check, Loader2, Eye, Pencil, Link2, Wifi, WifiOff, Download, FileText, Presentation, LayoutGrid, BarChart3, Brain } from 'lucide-react';
import { Progress } from '@/components/ui/progress';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';
import { API, EXPORT_URL } from '@/config/api';
import { ExecutiveSummary } from '@/components/canvas/ExecutiveSummary';

export const CanvasEngine = () => {
  const { canvasId } = useParams();
  const navigate = useNavigate();
  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [existingResponse, setExistingResponse] = useState(null);
  const [viewMode, setViewMode] = useState('edit');
  const [clientName, setClientName] = useState('');
  const [linkCopied, setLinkCopied] = useState(false);
  const [summary, setSummary] = useState(null);
  const [summaryLoading, setSummaryLoading] = useState(false);

  const handleGenerateSummary = async () => {
    if (!canvasId) return;
    setSummaryLoading(true);
    try {
      const res = await axios.get(`${API}/canvases/${canvasId}/export/summary`);
      if (res.data.success) {
        setSummary(res.data.summary);
        toast.success('Executive summary generated!');
      }
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to generate summary');
    } finally {
      setSummaryLoading(false);
    }
  };

  const copyShareLink = () => {
    navigator.clipboard.writeText(window.location.href).then(() => {
      setLinkCopied(true);
      toast.success('Shareable link copied!');
      setTimeout(() => setLinkCopied(false), 2000);
    }).catch(() => toast.error('Failed to copy'));
  };

  const effectiveCanvasId = canvasId || 'default';
  const {
    state, updateField, sendTyping, getFieldValue, isSaving,
    getCompletionPercentage, onlineCount, typingFields, wsConnected,
  } = useCollaborativeCanvas(effectiveCanvasId, clientName);

  // Load canvas configuration and existing response
  useEffect(() => {
    const loadConfig = async () => {
      try {
        let response;
        if (canvasId) {
          const canvasResponse = await axios.get(`${API}/canvases/${canvasId}`);
          response = { data: canvasResponse.data.config };
          setClientName(canvasResponse.data.client_name || '');

          // Load existing response if any
          const stateResponse = await axios.get(`${API}/canvas/${canvasId}`);
          if (stateResponse.data.answers && Object.keys(stateResponse.data.answers).length > 0) {
            setExistingResponse(stateResponse.data.answers);
            setViewMode('view');
          }
        } else {
          response = await axios.get(`${API}/canvas/config`);
        }
        setConfig(response.data);
        setLoading(false);
      } catch (err) {
        console.error('Failed to load canvas config:', err);
        setError('Failed to load canvas configuration');
        setLoading(false);
      }
    };
    loadConfig();
  }, [canvasId]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" data-testid="loading-state">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
          <p className="mt-4 text-muted-foreground">Loading canvas...</p>
        </div>
      </div>
    );
  }

  if (error || !config) {
    return (
      <div className="min-h-screen flex items-center justify-center" data-testid="error-state">
        <div className="text-center">
          <p className="text-destructive">{error || 'Configuration not found'}</p>
        </div>
      </div>
    );
  }

  const totalQuestions = config.sections.reduce((sum, section) => sum + section.questions.length, 0);
  const completionPercentage = viewMode === 'view' && existingResponse
    ? (() => {
        const answered = Object.values(existingResponse).filter(v => {
          if (Array.isArray(v)) return v.length > 0;
          if (typeof v === 'string') return v.trim().length > 0;
          return v !== null && v !== undefined;
        }).length;
        return totalQuestions > 0 ? Math.round((answered / totalQuestions) * 100) : 0;
      })()
    : getCompletionPercentage(totalQuestions);

  const displayValue = (questionId) => {
    if (viewMode === 'view' && existingResponse) {
      return existingResponse[questionId] || '';
    }
    return getFieldValue(questionId);
  };
  const isReadOnly = viewMode === 'view';

  const displayName = config.clientName || clientName || 'Strategy Canvas';
  const nameParts = displayName.includes('×') ? displayName.split('×') : displayName.includes('x') ? displayName.split(/\bx\b/i) : [displayName];

  // Wrap onChange to also send typing indicator
  const handleFieldChange = (fieldId, value) => {
    updateField(fieldId, value);
  };

  const handleFieldFocus = (fieldId) => {
    sendTyping(fieldId);
  };

  return (
    <div className="min-h-screen" data-testid="canvas-engine">
      <AppHeader />

      {/* Inline Progress Bar - below header */}
      <div className="sticky top-0 z-30 bg-background/80 backdrop-blur-md border-b border-border" data-testid="progress-bar">
        <div className="max-w-4xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-4 flex-1">
            <span className="text-sm text-muted-foreground font-medium">Progress</span>
            <div className="flex-1 max-w-xs">
              <Progress value={completionPercentage} className="h-1" data-testid="progress-bar-fill" />
            </div>
            <span className="text-sm font-semibold text-foreground" data-testid="progress-percentage">{completionPercentage}%</span>
          </div>

          <div className="flex items-center gap-4">
            {/* Live online count from WebSocket */}
            <div className="flex items-center gap-2" data-testid="online-indicator">
              {wsConnected ? (
                <span className="relative flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                </span>
              ) : (
                <WifiOff className="w-3 h-3 text-amber-500" />
              )}
              <Users className="w-4 h-4 text-muted-foreground" />
              <span className="text-sm text-muted-foreground" data-testid="online-count">
                {onlineCount > 0 ? onlineCount : 1} online
              </span>
            </div>

            <div className="flex items-center gap-2" data-testid="save-status">
              {isSaving ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin text-primary" />
                  <span className="text-sm text-muted-foreground">Saving...</span>
                </>
              ) : wsConnected ? (
                <>
                  <Wifi className="w-4 h-4 text-emerald-500" />
                  <span className="text-sm text-emerald-500">Live</span>
                </>
              ) : (
                <>
                  <Check className="w-4 h-4 text-emerald-500" />
                  <span className="text-sm text-emerald-500">Saved</span>
                </>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Hero Section */}
      <div className="max-w-4xl mx-auto px-4 md:px-8 pt-16 pb-12" data-testid="hero-section">
        <div className="text-center">
          <h1 className="text-4xl md:text-5xl lg:text-6xl font-extrabold tracking-tight leading-tight" data-testid="hero-title">
            <span className="text-foreground">{nameParts[0].trim()}</span>
            {nameParts.length > 1 && (
              <>
                <span className="text-foreground/60"> × </span>
                <span className="text-gradient">{nameParts.slice(1).join('×').trim()}</span>
              </>
            )}
            {nameParts.length === 1 && (
              <>
                <br />
                <span className="text-gradient">AI Strategy Canvas</span>
              </>
            )}
          </h1>

          <div className="flex items-center justify-center gap-2 mt-6">
            <Sparkles className="w-5 h-5 text-primary" />
            <p className="text-base md:text-lg text-muted-foreground">
              {totalQuestions} strategic questions across {config.sections.length} phases
            </p>
          </div>

          {/* Share + View/Edit Toggle */}
          <div className="mt-8 flex items-center justify-center gap-3" data-testid="canvas-actions">
            {canvasId && (
              <>
                <Button
                  onClick={copyShareLink}
                  variant="outline"
                  size="lg"
                  data-testid="share-link-btn"
                >
                  {linkCopied ? <Check className="w-4 h-4 mr-2 text-emerald-500" /> : <Link2 className="w-4 h-4 mr-2" />}
                  {linkCopied ? 'Copied!' : 'Share Link'}
                </Button>
                <Button
                  onClick={() => navigate(`/canvas/${canvasId}/spatial`)}
                  variant="outline"
                  size="lg"
                  data-testid="canvas-view-btn"
                >
                  <LayoutGrid className="w-4 h-4 mr-2" />
                  Canvas View
                </Button>
              </>
            )}
            {existingResponse && (
              <>
                <Button
                  onClick={() => setViewMode('view')}
                  variant={viewMode === 'view' ? 'default' : 'outline'}
                  size="lg"
                  data-testid="view-mode-btn"
                >
                  <Eye className="w-4 h-4 mr-2" />
                  View Response
                </Button>
                <Button
                  onClick={() => setViewMode('edit')}
                  variant={viewMode === 'edit' ? 'default' : 'outline'}
                  size="lg"
                  data-testid="edit-mode-btn"
                >
                  <Pencil className="w-4 h-4 mr-2" />
                  Edit Response
                </Button>
              </>
            )}
            {canvasId && (
              <>
                <Button
                  onClick={() => {
                    window.open(`${EXPORT_URL}/canvases/${canvasId}/export/pdf`, '_blank');
                    toast.success('Downloading PDF...');
                  }}
                  variant="outline"
                  size="lg"
                  data-testid="export-pdf-btn"
                >
                  <FileText className="w-4 h-4 mr-2" />
                  Export PDF
                </Button>
                <Button
                  onClick={() => {
                    window.open(`${EXPORT_URL}/canvases/${canvasId}/export/pptx`, '_blank');
                    toast.success('Downloading PPTX...');
                  }}
                  variant="outline"
                  size="lg"
                  data-testid="export-pptx-btn"
                >
                  <Presentation className="w-4 h-4 mr-2" />
                  Export PPTX
                </Button>
                <Button
                  onClick={() => navigate(`/canvas/${canvasId}/analytics`)}
                  variant="outline"
                  size="lg"
                  data-testid="analytics-btn"
                >
                  <BarChart3 className="w-4 h-4 mr-2" />
                  Analytics
                </Button>
                <Button
                  onClick={handleGenerateSummary}
                  disabled={summaryLoading}
                  variant="outline"
                  size="lg"
                  data-testid="ai-summary-btn"
                >
                  {summaryLoading ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary mr-2" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Brain className="w-4 h-4 mr-2" />
                      AI Summary
                    </>
                  )}
                </Button>
              </>
            )}
          </div>
        </div>

        <div className="mt-10 h-px bg-gradient-to-r from-transparent via-border to-transparent"></div>
      </div>

      {/* Executive Summary Modal */}
      {summary && <ExecutiveSummary summary={summary} onClose={() => setSummary(null)} />}

      {/* Sections */}
      {config.sections.map((section, sectionIdx) => {
        const gradientMap = {
          blue: 'linear-gradient(90deg, rgba(59, 130, 246, 0.15) 0%, transparent 100%)',
          purple: 'linear-gradient(90deg, rgba(168, 85, 247, 0.15) 0%, transparent 100%)',
          green: 'linear-gradient(90deg, rgba(34, 197, 94, 0.15) 0%, transparent 100%)',
          amber: 'linear-gradient(90deg, rgba(251, 191, 36, 0.15) 0%, transparent 100%)'
        };

        return (
          <React.Fragment key={section.id}>
            {sectionIdx > 0 && (
              <div className="max-w-4xl mx-auto px-4 md:px-8">
                <div className="h-px bg-gradient-to-r from-transparent via-border to-transparent"></div>
              </div>
            )}

            <section
              className="canvas-section"
              style={{ background: gradientMap[section.color] }}
              data-testid={`section-${section.id}`}
            >
              <div className="max-w-4xl mx-auto">
                <SectionHeader section={section} />

                <div className="mt-10">
                  {section.questions.map((question) => (
                    <div key={question.id} className="canvas-card" data-testid={`question-card-${question.id}`}>
                      {/* Typing indicator */}
                      {typingFields[question.id] && (
                        <div className="flex items-center gap-2 mb-2 text-xs text-primary animate-pulse" data-testid={`typing-indicator-${question.id}`}>
                          <div className="flex gap-0.5">
                            <span className="w-1.5 h-1.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '0ms' }}></span>
                            <span className="w-1.5 h-1.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '150ms' }}></span>
                            <span className="w-1.5 h-1.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '300ms' }}></span>
                          </div>
                          <span>Someone is editing...</span>
                        </div>
                      )}
                      <QuestionCard
                        question={question}
                        value={displayValue(question.id)}
                        onChange={isReadOnly ? () => {} : handleFieldChange}
                        onFocus={() => handleFieldFocus(question.id)}
                        readOnly={isReadOnly}
                      />
                    </div>
                  ))}
                </div>
              </div>
            </section>
          </React.Fragment>
        );
      })}

      {/* Strategic Snapshot */}
      <section className="canvas-section bg-gradient-to-b from-background to-secondary/20" data-testid="strategic-snapshot">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-12">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 border border-primary/20 mb-4">
              <Zap className="w-4 h-4 text-primary" />
              <span className="text-sm font-semibold text-primary uppercase tracking-wider">Auto-Generated</span>
            </div>
            <h2 className="text-3xl md:text-4xl font-bold tracking-tight mb-3">
              Strategic Snapshot
            </h2>
            <p className="text-base md:text-lg text-muted-foreground">
              Live summary of your {displayName}
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-4">
            {config.sections.map((section) => (
              section.questions.map((question) => {
                const value = displayValue(question.id);
                if (!value || (Array.isArray(value) && value.length === 0)) return null;

                return (
                  <div
                    key={question.id}
                    className="bg-card/50 backdrop-blur-sm border border-border/50 rounded-lg p-5 hover:border-primary/30 transition-all"
                    data-testid={`snapshot-${question.id}`}
                  >
                    <p className="text-xs uppercase tracking-widest text-muted-foreground mb-2 font-semibold">
                      {question.label}
                    </p>
                    <p className="text-sm text-foreground/90 leading-relaxed">
                      {Array.isArray(value) ? value.join(', ') : String(value)}
                    </p>
                  </div>
                );
              })
            ))}
          </div>

          {Object.keys(state).length === 0 && !existingResponse && (
            <div className="text-center py-12">
              <p className="text-muted-foreground">Start answering questions to see your strategic snapshot</p>
            </div>
          )}
        </div>
      </section>

      {/* Footer */}
      <CanvasFooter
        clientName={nameParts[0].trim()}
        totalQuestions={totalQuestions}
        totalPhases={config.sections.length}
      />
    </div>
  );
};
