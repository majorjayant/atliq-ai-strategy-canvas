import React, { useState, useEffect, useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { BarChart3, ArrowLeft, Users, CheckCircle2, AlertTriangle, PieChart } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { AppHeader } from '@/components/AppHeader';
import { toast } from 'sonner';
import { API } from '@/config/api';

export const CanvasAnalytics = () => {
  const { canvasId } = useParams();
  const navigate = useNavigate();
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!canvasId) return;
    const load = async () => {
      try {
        const res = await axios.get(`${API}/canvases/${canvasId}/analytics`);
        setAnalytics(res.data);
      } catch (err) {
        console.error('Failed to load analytics:', err);
        toast.error('Failed to load analytics');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [canvasId]);

  const topSkipped = useMemo(() => {
    if (!analytics) return [];
    return [...analytics.question_stats]
      .sort((a, b) => b.skip_rate - a.skip_rate)
      .slice(0, 5);
  }, [analytics]);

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

  if (!analytics) {
    return (
      <div className="min-h-screen bg-background">
        <AppHeader showBackToDashboard />
        <div className="max-w-4xl mx-auto px-4 py-12 text-center">
          <p className="text-muted-foreground">No analytics available</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      <AppHeader showBackToDashboard />

      <div className="max-w-6xl mx-auto px-4 md:px-8 py-8">
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <Button variant="ghost" size="icon" onClick={() => navigate(-1)}>
            <ArrowLeft className="w-4 h-4" />
          </Button>
          <div>
            <div className="flex items-center gap-2">
              <BarChart3 className="w-6 h-6 text-primary" />
              <h1 className="text-2xl font-bold">Canvas Analytics</h1>
            </div>
            <p className="text-sm text-muted-foreground mt-1">
              {analytics.client_name}
            </p>
          </div>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="canvas-card text-center">
            <Users className="w-5 h-5 text-primary mx-auto mb-2" />
            <p className="text-2xl font-bold">{analytics.total_responses}</p>
            <p className="text-xs text-muted-foreground">Responses</p>
          </div>
          <div className="canvas-card text-center">
            <CheckCircle2 className="w-5 h-5 text-emerald-500 mx-auto mb-2" />
            <p className="text-2xl font-bold">{analytics.overall_completion}%</p>
            <p className="text-xs text-muted-foreground">Completion</p>
          </div>
          <div className="canvas-card text-center">
            <PieChart className="w-5 h-5 text-blue-500 mx-auto mb-2" />
            <p className="text-2xl font-bold">{analytics.section_stats.length}</p>
            <p className="text-xs text-muted-foreground">Sections</p>
          </div>
          <div className="canvas-card text-center">
            <AlertTriangle className="w-5 h-5 text-amber-500 mx-auto mb-2" />
            <p className="text-2xl font-bold">
              {analytics.question_stats.filter(q => q.skip_rate > 50).length}
            </p>
            <p className="text-xs text-muted-foreground">High Skip-Rate Questions</p>
          </div>
        </div>

        {/* Section Completion */}
        <div className="canvas-card mb-8">
          <h2 className="text-lg font-bold mb-4">Completion by Section</h2>
          <div className="space-y-4">
            {analytics.section_stats.map((s) => (
              <div key={s.id}>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-medium">
                    Phase {s.phase}: {s.title}
                  </span>
                  <span className="text-sm text-muted-foreground">
                    {s.completion_pct}% ({s.question_count} questions)
                  </span>
                </div>
                <Progress value={s.completion_pct} className="h-2" />
              </div>
            ))}
          </div>
        </div>

        {/* Most Skipped Questions */}
        {topSkipped.length > 0 && (
          <div className="canvas-card mb-8">
            <h2 className="text-lg font-bold mb-4">Most Skipped Questions</h2>
            <div className="space-y-3">
              {topSkipped.map((q) => (
                <div key={q.id} className="flex items-center justify-between p-3 rounded-lg bg-secondary/30">
                  <div>
                    <p className="text-sm font-medium">{q.id.toUpperCase()} - {q.label}</p>
                    <p className="text-xs text-muted-foreground">{q.componentType}</p>
                  </div>
                  <span className={`text-sm font-bold ${q.skip_rate > 50 ? 'text-red-500' : 'text-amber-500'}`}>
                    {q.skip_rate}% skipped
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Response Distributions */}
        <div className="canvas-card mb-8">
          <h2 className="text-lg font-bold mb-4">Response Distributions</h2>
          <div className="grid md:grid-cols-2 gap-4">
            {analytics.question_stats
              .filter(q => q.distribution || q.average != null)
              .map((q) => (
                <div key={q.id} className="p-4 rounded-lg bg-secondary/20 border border-border">
                  <p className="text-sm font-semibold mb-2">{q.id.toUpperCase()} - {q.label}</p>

                  {q.distribution && (
                    <div className="space-y-1.5">
                      {Object.entries(q.distribution)
                        .sort(([,a], [,b]) => b - a)
                        .map(([option, count]) => {
                          const total = Object.values(q.distribution).reduce((s, v) => s + v, 0);
                          const pct = Math.round((count / total) * 100);
                          return (
                            <div key={option}>
                              <div className="flex items-center justify-between text-xs mb-0.5">
                                <span className="truncate mr-2">{option}</span>
                                <span className="text-muted-foreground shrink-0">{count} ({pct}%)</span>
                              </div>
                              <div className="h-1.5 bg-secondary rounded-full overflow-hidden">
                                <div
                                  className="h-full bg-primary rounded-full transition-all"
                                  style={{ width: `${pct}%` }}
                                />
                              </div>
                            </div>
                          );
                        })}
                    </div>
                  )}

                  {q.average != null && (
                    <div className="flex items-center gap-4 text-sm">
                      <span>Avg: <span className="font-bold text-primary">{q.average}</span></span>
                      <span className="text-muted-foreground">Min: {q.min}</span>
                      <span className="text-muted-foreground">Max: {q.max}</span>
                    </div>
                  )}

                  <p className="text-xs text-muted-foreground mt-2">
                    {q.response_count} response{q.response_count !== 1 ? 's' : ''}
                  </p>
                </div>
              ))}
          </div>
        </div>
      </div>
    </div>
  );
};
