import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import axios from 'axios';
import { GitCompareArrows, ArrowLeft, AlertCircle, CheckCircle2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { AppHeader } from '@/components/AppHeader';
import { toast } from 'sonner';
import { API } from '@/config/api';

export const CanvasCompare = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(true);
  const [canvasList, setCanvasList] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [selecting, setSelecting] = useState(false);

  // Load from URL params or show selector
  useEffect(() => {
    const ids = searchParams.get('ids');
    if (ids) {
      const parsed = ids.split(',').filter(Boolean);
      if (parsed.length >= 2) {
        setSelectedIds(parsed);
        loadComparison(parsed);
        return;
      }
    }
    setSelecting(true);
    loadCanvasList();
  }, [searchParams]);

  const loadCanvasList = async () => {
    try {
      const res = await axios.get(`${API}/canvases`);
      setCanvasList(res.data);
    } catch (err) {
      toast.error('Failed to load canvases');
    } finally {
      setLoading(false);
    }
  };

  const loadComparison = async (ids) => {
    setLoading(true);
    try {
      const res = await axios.post(`${API}/canvases/compare`, ids);
      setComparison(res.data);
      setSelecting(false);
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Comparison failed');
    } finally {
      setLoading(false);
    }
  };

  const toggleSelect = (id) => {
    setSelectedIds(prev => {
      if (prev.includes(id)) return prev.filter(x => x !== id);
      if (prev.length >= 3) { toast.error('Select up to 3 canvases'); return prev; }
      return [...prev, id];
    });
  };

  const handleCompare = () => {
    if (selectedIds.length < 2) { toast.error('Select at least 2 canvases'); return; }
    navigate(`/compare?ids=${selectedIds.join(',')}`);
    loadComparison(selectedIds);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background">
        <AppHeader showBackToDashboard />
        <div className="flex items-center justify-center py-24">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
        </div>
      </div>
    );
  }

  // Canvas selector
  if (selecting) {
    return (
      <div className="min-h-screen bg-background">
        <AppHeader showBackToDashboard />
        <div className="max-w-4xl mx-auto px-4 md:px-8 py-8">
          <div className="flex items-center gap-3 mb-6">
            <Button variant="ghost" size="icon" onClick={() => navigate('/')}>
              <ArrowLeft className="w-4 h-4" />
            </Button>
            <div>
              <div className="flex items-center gap-2">
                <GitCompareArrows className="w-6 h-6 text-primary" />
                <h1 className="text-2xl font-bold">Compare Canvases</h1>
              </div>
              <p className="text-sm text-muted-foreground mt-1">
                Select 2-3 canvases to compare side-by-side
              </p>
            </div>
          </div>

          <div className="space-y-2 mb-6">
            {canvasList.map((c) => (
              <button
                key={c.id}
                onClick={() => toggleSelect(c.id)}
                className={`w-full flex items-center justify-between p-4 rounded-lg border transition-all text-left ${
                  selectedIds.includes(c.id)
                    ? 'border-primary bg-primary/5'
                    : 'border-border hover:border-primary/30'
                }`}
              >
                <div>
                  <p className="font-medium">{c.client_name}</p>
                  <p className="text-xs text-muted-foreground">
                    {c.question_count} questions | {c.completion_percentage}% complete
                  </p>
                </div>
                {selectedIds.includes(c.id) && (
                  <CheckCircle2 className="w-5 h-5 text-primary shrink-0" />
                )}
              </button>
            ))}
          </div>

          <Button onClick={handleCompare} disabled={selectedIds.length < 2} className="w-full" size="lg">
            <GitCompareArrows className="w-4 h-4 mr-2" />
            Compare {selectedIds.length} Canvas{selectedIds.length !== 1 ? 'es' : ''}
          </Button>
        </div>
      </div>
    );
  }

  // Comparison view
  if (!comparison) return null;

  const canvasCount = comparison.canvases.length;

  return (
    <div className="min-h-screen bg-background">
      <AppHeader showBackToDashboard />

      <div className="max-w-7xl mx-auto px-4 md:px-8 py-8">
        {/* Header */}
        <div className="flex items-center gap-3 mb-6">
          <Button variant="ghost" size="icon" onClick={() => { setSelecting(true); setComparison(null); }}>
            <ArrowLeft className="w-4 h-4" />
          </Button>
          <div>
            <div className="flex items-center gap-2">
              <GitCompareArrows className="w-6 h-6 text-primary" />
              <h1 className="text-2xl font-bold">Strategy Comparison</h1>
            </div>
            <p className="text-sm text-muted-foreground">
              {comparison.diffs.length} difference{comparison.diffs.length !== 1 ? 's' : ''} found
            </p>
          </div>
        </div>

        {/* Canvas headers */}
        <div className={`grid grid-cols-${canvasCount + 1} gap-3 mb-6`}
          style={{ gridTemplateColumns: `200px repeat(${canvasCount}, 1fr)` }}
        >
          <div />
          {comparison.canvases.map((c) => (
            <div key={c.id} className="canvas-card text-center">
              <p className="font-bold text-sm truncate">{c.client_name}</p>
              <p className="text-xs text-muted-foreground">{c.completion_percentage}% complete</p>
            </div>
          ))}
        </div>

        {/* Sections + Questions */}
        {comparison.sections.map((section) => (
          <div key={section.title} className="mb-6">
            <div className="flex items-center gap-2 mb-3 px-2">
              <span className="text-xs font-bold uppercase tracking-wider text-primary">
                Phase {section.phase}
              </span>
              <h3 className="font-bold">{section.title}</h3>
            </div>

            <div className="space-y-2">
              {section.questions.map((q, qIdx) => (
                <div
                  key={qIdx}
                  className={`grid gap-3 p-3 rounded-lg border ${
                    q.has_diff ? 'border-amber-500/30 bg-amber-500/5' : 'border-border'
                  }`}
                  style={{ gridTemplateColumns: `200px repeat(${canvasCount}, 1fr)` }}
                >
                  <div className="flex items-start gap-2">
                    {q.has_diff && <AlertCircle className="w-3.5 h-3.5 text-amber-500 shrink-0 mt-0.5" />}
                    <div>
                      <p className="text-xs font-semibold">{q.label}</p>
                      <p className="text-[10px] text-muted-foreground">{q.componentType}</p>
                    </div>
                  </div>
                  {q.values.map((val, vIdx) => (
                    <div key={vIdx} className="text-sm">
                      {val ? (
                        <span className={q.has_diff ? 'font-medium' : ''}>
                          {Array.isArray(val) ? val.join(', ') : String(val)}
                        </span>
                      ) : (
                        <span className="text-muted-foreground italic text-xs">Not answered</span>
                      )}
                    </div>
                  ))}
                </div>
              ))}
            </div>
          </div>
        ))}

        {comparison.diffs.length === 0 && (
          <div className="text-center py-12">
            <CheckCircle2 className="w-12 h-12 text-emerald-500 mx-auto mb-3" />
            <p className="text-lg font-bold">No differences found</p>
            <p className="text-muted-foreground">All canvases have identical responses</p>
          </div>
        )}
      </div>
    </div>
  );
};
