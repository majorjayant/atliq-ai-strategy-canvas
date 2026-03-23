import React, { useState } from 'react';
import axios from 'axios';
import { Sparkles, FileText, Zap, ArrowRight, CheckCircle2, AlertCircle, Eye, Code, Brain, ShieldCheck } from 'lucide-react';
import { QualityReport } from '@/components/canvas/QualityReport';
import { Textarea } from '@/components/ui/textarea';
import { Button } from '@/components/ui/button';
import { AppHeader } from '@/components/AppHeader';
import { toast } from 'sonner';
import { API } from '@/config/api';

const SAMPLE_TEXT = `Phase 1: Company Overview
Context: Understanding your business fundamentals.

1. Company Mission: What is the core purpose of your company?

Reasoning: This helps align all initiatives with your fundamental goals.

2. Target Market: Who are your primary customers?

Options:
- Small Businesses (1-50 employees)
- Mid-Market Companies (51-500 employees)
- Enterprise (500+ employees)
- Consumers (B2C)

Reasoning: Understanding your audience shapes product development.

Phase 2: Product Strategy
Context: Defining what you're building.

3. Key Features: What features are essential for your product?

Options:
- User Dashboard
- Analytics & Reporting
- Mobile App
- API Integration

Reasoning: Prioritizing features prevents scope creep.`;

const INSTRUCTIONS = [
  {
    title: 'Start with Phases',
    desc: 'Phase 1: Your Phase Title',
    example: 'Phase 1: Strategic Alignment'
  },
  {
    title: 'Add Context (Optional)',
    desc: 'Context: Brief description...',
    example: 'Context: Understanding your business goals.'
  },
  {
    title: 'Write Questions',
    desc: '1. Question Label: Question text?',
    example: '1. Company Mission: What is your core purpose?'
  },
  {
    title: 'Add Options (Optional)',
    desc: 'Options:\n- Option 1\n- Option 2',
    example: 'Options:\n- Premium Tier\n- Standard Plan'
  },
  {
    title: 'Include Reasoning',
    desc: 'Reasoning: Why this matters...',
    example: 'Reasoning: This aligns strategy with execution.'
  }
];

export const CanvasBuilder = () => {
  const [rawText, setRawText] = useState('');
  const [clientName, setClientName] = useState('');
  const [loading, setLoading] = useState(false);
  const [generatedConfig, setGeneratedConfig] = useState(null);
  const [step, setStep] = useState(1); // 1: Input, 2: Preview, 3: Success
  const [showJSON, setShowJSON] = useState(false);
  const [useAI, setUseAI] = useState(false);
  const [aiMetadata, setAiMetadata] = useState(null);
  const [audit, setAudit] = useState(null);

  const handleLoadSample = () => {
    setRawText(SAMPLE_TEXT);
    setClientName('Sample Product Canvas');
    toast.success('Sample loaded! Click Generate to see it in action.');
  };

  const handleGenerate = async () => {
    if (!rawText.trim()) {
      toast.error('Please enter your questionnaire text');
      return;
    }

    setLoading(true);
    setAiMetadata(null);
    setAudit(null);
    try {
      const endpoint = useAI ? `${API}/parse/ai` : `${API}/parse`;
      const response = await axios.post(endpoint, {
        raw_text: rawText,
        client_name: clientName || 'My Strategy Canvas'
      });

      if (response.data.success) {
        setGeneratedConfig(response.data.config);
        if (response.data.ai_metadata) {
          setAiMetadata(response.data.ai_metadata);
        }
        if (response.data.audit) {
          setAudit(response.data.audit);
        }
        setStep(2);
        toast.success(useAI ? 'AI canvas generated!' : 'Canvas generated successfully!');
      } else {
        toast.error('Failed to generate canvas');
      }
    } catch (error) {
      console.error('Parse error:', error);
      const detail = error.response?.data?.detail || 'Failed to parse questionnaire';
      toast.error(detail);
      // If AI fails, suggest fallback
      if (useAI) {
        toast.info('Tip: Try "Quick Generate" for instant rule-based parsing.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleDeploy = async () => {
    setLoading(true);
    try {
      // Create new canvas in database
      const response = await axios.post(`${API}/canvas/deploy`, generatedConfig);
      
      if (response.data.success) {
        const newCanvasId = response.data.canvas_id;
        setStep(3);
        toast.success('Canvas deployed successfully!');
        
        // Redirect to the new canvas
        setTimeout(() => {
          window.location.href = `/canvas/${newCanvasId}`;
        }, 2000);
      }
    } catch (error) {
      console.error('Deploy error:', error);
      toast.error('Deployment failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background" data-testid="canvas-builder">
      <AppHeader showBackToDashboard />
      
      {/* Hero Header */}
      <div className="border-b border-border bg-gradient-to-r from-primary/10 via-background to-background">
        <div className="max-w-7xl mx-auto px-4 md:px-8 py-12">
          <div className="flex items-center gap-3 mb-4">
            <Sparkles className="w-8 h-8 text-primary" />
            <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight" data-testid="builder-title">
              Strategy Canvas Builder
            </h1>
          </div>
          <p className="text-lg text-muted-foreground max-w-2xl">
            Write your questionnaire in plain text, and we'll instantly transform it into a beautiful, interactive canvas.
          </p>
        </div>
      </div>

      {step === 1 && (
        <div className="max-w-7xl mx-auto px-4 md:px-8 py-12">
          <div className="grid md:grid-cols-2 gap-8">
            {/* Instructions Panel */}
            <div>
              <div className="sticky top-4">
                <div className="canvas-card">
                  <div className="flex items-center gap-2 mb-4">
                    <FileText className="w-5 h-5 text-primary" />
                    <h2 className="text-xl font-bold">How to Write Your Questionnaire</h2>
                  </div>
                  
                  <div className="space-y-4">
                    {INSTRUCTIONS.map((item, idx) => (
                      <div key={idx} className="border-l-2 border-primary/30 pl-4">
                        <p className="text-sm font-semibold text-foreground mb-1">
                          {idx + 1}. {item.title}
                        </p>
                        <p className="text-xs text-muted-foreground mb-2">{item.desc}</p>
                        <div className="bg-secondary/50 rounded p-2">
                          <code className="text-xs text-primary whitespace-pre">{item.example}</code>
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="mt-6 pt-6 border-t border-border">
                    <p className="text-sm text-muted-foreground mb-3">Not sure where to start?</p>
                    <Button 
                      onClick={handleLoadSample} 
                      variant="outline" 
                      className="w-full"
                      data-testid="load-sample-btn"
                    >
                      <Zap className="w-4 h-4 mr-2" />
                      Load Sample Questionnaire
                    </Button>
                  </div>
                </div>
              </div>
            </div>

            {/* Input Panel */}
            <div>
              <div className="canvas-card">
                <div className="mb-4">
                  <label className="text-sm font-semibold block mb-2">Canvas Name</label>
                  <input
                    type="text"
                    value={clientName}
                    onChange={(e) => setClientName(e.target.value)}
                    placeholder="e.g., Product Strategy Canvas"
                    className="input-canvas w-full"
                    data-testid="canvas-name-input"
                  />
                </div>

                <div className="mb-4">
                  <label className="text-sm font-semibold block mb-2">
                    Your Questionnaire
                    <span className="text-muted-foreground font-normal ml-2">
                      ({rawText.length} characters)
                    </span>
                  </label>
                  <Textarea
                    value={rawText}
                    onChange={(e) => setRawText(e.target.value)}
                    placeholder="Paste or type your questionnaire here...\n\nPhase 1: Your Phase Title\nContext: Brief description...\n\n1. Question Label: Question text?\n\nReasoning: Why this matters..."
                    className="textarea-canvas font-mono text-sm"
                    style={{ minHeight: '500px' }}
                    data-testid="questionnaire-input"
                  />
                </div>

                {/* AI / Quick Toggle */}
                <div className="flex items-center gap-2 mb-4 p-3 rounded-lg bg-secondary/50 border border-border">
                  <button
                    type="button"
                    onClick={() => setUseAI(false)}
                    className={`flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-md text-sm font-medium transition-all ${
                      !useAI
                        ? 'bg-primary text-primary-foreground shadow-sm'
                        : 'text-muted-foreground hover:text-foreground hover:bg-secondary'
                    }`}
                    data-testid="quick-generate-toggle"
                  >
                    <Zap className="w-4 h-4" />
                    Quick Generate
                  </button>
                  <button
                    type="button"
                    onClick={() => setUseAI(true)}
                    className={`flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-md text-sm font-medium transition-all ${
                      useAI
                        ? 'bg-primary text-primary-foreground shadow-sm'
                        : 'text-muted-foreground hover:text-foreground hover:bg-secondary'
                    }`}
                    data-testid="ai-generate-toggle"
                  >
                    <Brain className="w-4 h-4" />
                    AI Generate
                  </button>
                </div>
                {useAI && (
                  <p className="text-xs text-muted-foreground mb-4">
                    AI analyzes your text semantically — identifying strategic clusters, inferring context, and generating richer canvases. Takes ~10 seconds.
                  </p>
                )}

                <Button
                  onClick={handleGenerate}
                  disabled={loading || !rawText.trim()}
                  className="w-full bg-primary hover:bg-primary/90"
                  size="lg"
                  data-testid="generate-btn"
                >
                  {loading ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      {useAI ? 'AI is analyzing...' : 'Generating...'}
                    </>
                  ) : (
                    <>
                      {useAI ? <Brain className="w-4 h-4 mr-2" /> : <Sparkles className="w-4 h-4 mr-2" />}
                      {useAI ? 'Generate with AI' : 'Generate Canvas'}
                      <ArrowRight className="w-4 h-4 ml-2" />
                    </>
                  )}
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

      {step === 2 && generatedConfig && (
        <div className="max-w-5xl mx-auto px-4 md:px-8 py-12">
          <div className="canvas-card">
            <div className="flex items-center justify-between mb-6">
              <div>
                <div className="flex items-center gap-2 mb-2">
                  <CheckCircle2 className="w-6 h-6 text-emerald-500" />
                  <h2 className="text-2xl font-bold">Canvas Generated!</h2>
                </div>
                <p className="text-muted-foreground">Review your canvas configuration below</p>
              </div>
              <Button 
                onClick={() => setStep(1)} 
                variant="outline"
                data-testid="back-btn"
              >
                ← Edit
              </Button>
            </div>

            {/* Stats Cards */}
            <div className="grid grid-cols-3 gap-4 mb-6">
              <div className="bg-secondary/50 rounded-lg p-4 border border-border">
                <p className="text-sm text-muted-foreground mb-1">Canvas Name</p>
                <p className="text-lg font-bold">{generatedConfig.clientName}</p>
              </div>
              <div className="bg-secondary/50 rounded-lg p-4 border border-border">
                <p className="text-sm text-muted-foreground mb-1">Phases</p>
                <p className="text-lg font-bold">{generatedConfig.sections?.length || 0}</p>
              </div>
              <div className="bg-secondary/50 rounded-lg p-4 border border-border">
                <p className="text-sm text-muted-foreground mb-1">Questions</p>
                <p className="text-lg font-bold">
                  {generatedConfig.sections?.reduce((sum, s) => sum + s.questions.length, 0) || 0}
                </p>
              </div>
            </div>

            {/* AI metadata badge */}
            {aiMetadata && (
              <div className="flex items-center gap-3 mb-6 p-3 rounded-lg bg-primary/5 border border-primary/20">
                <Brain className="w-4 h-4 text-primary shrink-0" />
                <span className="text-xs text-muted-foreground">
                  Generated by <span className="font-medium text-foreground">{aiMetadata.model}</span>
                  {' '} in {(aiMetadata.latency_ms / 1000).toFixed(1)}s
                  {' · '}{aiMetadata.input_tokens + aiMetadata.output_tokens} tokens
                </span>
              </div>
            )}

            {/* Quality Report */}
            {audit && (
              <div className="mb-6">
                <QualityReport audit={audit} />
              </div>
            )}

            {/* Preview */}
            <div className="mb-6">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-lg font-semibold">Preview</h3>
                <Button 
                  onClick={() => setShowJSON(!showJSON)} 
                  variant="ghost" 
                  size="sm"
                  data-testid="toggle-json-btn"
                >
                  <Code className="w-4 h-4 mr-2" />
                  {showJSON ? 'Hide JSON' : 'Show JSON'}
                </Button>
              </div>

              {showJSON ? (
                <div className="bg-secondary/50 rounded-lg p-4 max-h-96 overflow-auto">
                  <pre className="text-xs">
                    <code>{JSON.stringify(generatedConfig, null, 2)}</code>
                  </pre>
                </div>
              ) : (
                <div className="space-y-4 max-h-96 overflow-auto">
                  {generatedConfig.sections?.map((section) => (
                    <div key={section.id} className="bg-secondary/30 rounded-lg p-4 border border-border">
                      <div className={`section-badge-${section.color} mb-2`}>
                        Phase {section.phase}
                      </div>
                      <h4 className="font-bold text-lg mb-1">{section.title}</h4>
                      <p className="text-sm text-muted-foreground mb-3">{section.description}</p>
                      <div className="space-y-2">
                        {section.questions.map((q) => (
                          <div key={q.id} className="bg-card rounded p-3 border border-border">
                            <p className="text-sm font-semibold">
                              {q.id.toUpperCase()} · {q.label}
                            </p>
                            <p className="text-xs text-muted-foreground mt-1">{q.description}</p>
                            <div className="flex items-center gap-2 mt-2">
                              <span className="text-xs px-2 py-1 rounded bg-primary/10 text-primary">
                                {q.componentType}
                              </span>
                              {q.options && (
                                <span className="text-xs text-muted-foreground">
                                  {q.options.length} options
                                </span>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Deploy Button */}
            <div className="flex gap-4">
              <Button 
                onClick={handleDeploy} 
                disabled={loading}
                className="flex-1 bg-primary hover:bg-primary/90"
                size="lg"
                data-testid="deploy-btn"
              >
                {loading ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Deploying...
                  </>
                ) : (
                  <>
                    <Eye className="w-4 h-4 mr-2" />
                    Deploy & View Canvas
                  </>
                )}
              </Button>
            </div>
          </div>
        </div>
      )}

      {step === 3 && (
        <div className="max-w-2xl mx-auto px-4 md:px-8 py-24 text-center">
          <div className="canvas-card">
            <CheckCircle2 className="w-16 h-16 text-emerald-500 mx-auto mb-4" />
            <h2 className="text-3xl font-bold mb-4">Canvas Deployed Successfully!</h2>
            <p className="text-muted-foreground mb-6">
              Redirecting you to your canvas...
            </p>
            <div className="flex items-center justify-center gap-2">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary"></div>
              <span className="text-sm text-muted-foreground">Loading canvas...</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};