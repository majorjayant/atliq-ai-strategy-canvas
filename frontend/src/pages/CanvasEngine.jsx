import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';
import { AppHeader } from '@/components/AppHeader';
import { CanvasFooter } from '@/components/CanvasFooter';
import { ProgressBar } from '@/components/canvas/ProgressBar';
import { SectionHeader } from '@/components/canvas/SectionHeader';
import { QuestionCard } from '@/components/canvas/QuestionCard';
import { useCanvasState } from '@/hooks/useCanvasState';
import { Zap, Sparkles } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const CanvasEngine = () => {
  const { canvasId } = useParams();
  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [existingResponse, setExistingResponse] = useState(null);
  const [viewMode, setViewMode] = useState('edit'); // 'edit' or 'view'
  
  const effectiveCanvasId = canvasId || 'default';
  const { state, updateField, getFieldValue, isSaving, getCompletionPercentage } = useCanvasState(effectiveCanvasId);

  // Track online status
  useEffect(() => {
    if (!canvasId) return;

    const updateOnlineStatus = async () => {
      try {
        await axios.post(`${API}/canvases/${canvasId}/online`);
      } catch (error) {
        console.error('Failed to update online status:', error);
      }
    };

    // Update immediately
    updateOnlineStatus();

    // Update every 10 seconds
    const interval = setInterval(updateOnlineStatus, 10000);

    // Cleanup on unmount
    return () => {
      clearInterval(interval);
      // Mark as offline
      axios.post(`${API}/canvases/${canvasId}/offline`).catch(() => {});
    };
  }, [canvasId]);

  // Load canvas configuration and existing response
  useEffect(() => {
    const loadConfig = async () => {
      try {
        let response;
        if (canvasId) {
          const canvasResponse = await axios.get(`${API}/canvases/${canvasId}`);
          response = { data: canvasResponse.data.config };
          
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
  const completionPercentage = getCompletionPercentage(totalQuestions);
  const displayValue = (questionId) => {
    if (viewMode === 'view' && existingResponse) {
      return existingResponse[questionId] || '';
    }
    return getFieldValue(questionId);
  };
  const isReadOnly = viewMode === 'view';

  return (
    <div className="min-h-screen" data-testid="canvas-engine">
      <AppHeader showBackToDashboard={!!canvasId} />
      
      <ProgressBar 
        percentage={completionPercentage} 
        isSaving={isSaving}
        onlineCount={1}
      />
      
      {/* Hero Section */}
      <div className="max-w-4xl mx-auto px-4 md:px-8 pt-16 pb-12" data-testid="hero-section">
        <div className="text-center">
          {/* Main Title */}
          <h1 className="text-4xl md:text-5xl lg:text-6xl font-extrabold tracking-tight leading-tight" data-testid="hero-title">
            <span className="text-foreground\">{config.clientName.split('×')[0].trim()}</span>
            <span className="text-foreground/60\"> × </span>
            <span className="text-gradient\">AtliQ AI Strategy Canvas</span>
          </h1>
          
          {/* Subtitle */}
          <div className=\"flex items-center justify-center gap-2 mt-6\">
            <Sparkles className=\"w-5 h-5 text-primary\" />
            <p className=\"text-lg text-muted-foreground\">
              {totalQuestions} strategic questions across {config.sections.length} phases — a collaborative onboarding experience to define, align and accelerate our AI partnership
            </p>
          </div>
          
          {/* View/Edit Toggle */}
          {existingResponse && (
            <div className="mt-8 flex items-center justify-center gap-3">
              <button
                onClick={() => setViewMode('view')}
                className={`px-6 py-3 rounded-lg font-semibold transition-all ${
                  viewMode === 'view'
                    ? 'bg-primary text-primary-foreground shadow-lg'
                    : 'bg-secondary text-secondary-foreground hover:bg-secondary/80'
                }`}
              >
                View Response
              </button>
              <button
                onClick={() => setViewMode('edit')}
                className={`px-6 py-3 rounded-lg font-semibold transition-all ${
                  viewMode === 'edit'
                    ? 'bg-primary text-primary-foreground shadow-lg'
                    : 'bg-secondary text-secondary-foreground hover:bg-secondary/80'
                }`}
              >
                Edit Response
              </button>
            </div>
          )}
        </div>
        
        <div className="mt-10 h-px bg-gradient-to-r from-transparent via-border to-transparent"></div>
      </div>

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
                    <div key={question.id} className={`canvas-card ${isReadOnly ? 'opacity-90' : ''}`} data-testid={`question-card-${question.id}`}>
                      <QuestionCard
                        question={question}
                        value={displayValue(question.id)}
                        onChange={isReadOnly ? () => {} : updateField}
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
      <section className="canvas-section" data-testid="strategic-snapshot">
        <div className="max-w-4xl mx-auto">
          <div className="animate-fade-up mb-10">
            <div className="section-badge-blue">
              <Zap className="w-4 h-4" />
              <span className="text-xs font-semibold uppercase tracking-wider">Strategic Snapshot</span>
            </div>
            <h2 className="text-3xl md:text-4xl font-bold tracking-tight mt-4">
              Your Response Summary
            </h2>
            <p className="text-lg text-muted-foreground mt-2">
              A real-time overview of your strategic inputs
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            {config.sections.map((section) => (
              section.questions.map((question) => {
                const value = getFieldValue(question.id);
                if (!value || (Array.isArray(value) && value.length === 0)) return null;
                
                return (
                  <div key={question.id} className="snapshot-card" data-testid={`snapshot-${question.id}`}>
                    <p className="text-xs uppercase tracking-widest text-muted-foreground mb-2 font-medium">
                      {question.id.toUpperCase()} · {question.label}
                    </p>
                    <p className="text-sm text-foreground">
                      {Array.isArray(value) ? value.join(', ') : value}
                    </p>
                  </div>
                );
              })
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8" data-testid="footer">
        <div className="max-w-4xl mx-auto px-4 md:px-8 text-center text-sm text-muted-foreground">
          <p>Powered by AtliQ Strategy Canvas Engine v2.0</p>
          <p className="mt-2">Auto-saving enabled · {totalQuestions} questions · {completionPercentage}% complete</p>
        </div>
      </footer>
    </div>
  );
};