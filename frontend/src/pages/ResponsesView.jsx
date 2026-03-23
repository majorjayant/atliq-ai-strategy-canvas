import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { ArrowLeft, Download, Filter, Calendar } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';

import { API } from '@/config/api';

export const ResponsesView = () => {
  const { canvasId } = useParams();
  const navigate = useNavigate();
  const [canvas, setCanvas] = useState(null);
  const [responses, setResponses] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [canvasId]);

  const loadData = async () => {
    try {
      const [canvasRes, responsesRes] = await Promise.all([
        axios.get(`${API}/canvases/${canvasId}`),
        axios.get(`${API}/canvases/${canvasId}/responses`)
      ]);
      setCanvas(canvasRes.data);
      setResponses(responsesRes.data);
      setLoading(false);
    } catch (error) {
      console.error('Failed to load data:', error);
      toast.error('Failed to load responses');
      setLoading(false);
    }
  };

  const handleExportCSV = () => {
    if (responses.length === 0) {
      toast.error('No responses to export');
      return;
    }

    // Get all question IDs
    const questionIds = new Set();
    responses.forEach(r => {
      Object.keys(r.answers).forEach(qId => questionIds.add(qId));
    });

    // Create CSV
    const headers = ['Response ID', 'Date', ...Array.from(questionIds)];
    const rows = responses.map(r => [
      r.id,
      new Date(r.updated_at).toLocaleString(),
      ...Array.from(questionIds).map(qId => {
        const val = r.answers[qId];
        if (Array.isArray(val)) return val.join('; ');
        return val || '';
      })
    ]);

    // Proper CSV escaping: quote all cells, escape internal quotes, strip CSV injection prefixes
    const escapeCell = (cell) => {
      let str = String(cell ?? '');
      // Strip leading formula characters to prevent CSV injection
      str = str.replace(/^[=+\-@\t\r]/, "'$&");
      // Escape quotes by doubling them, then wrap in quotes
      return `"${str.replace(/"/g, '""')}"`;
    };
    const csv = [headers, ...rows].map(row => row.map(escapeCell).join(',')).join('\n');

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${canvas?.client_name || 'canvas'}-responses.csv`;
    a.click();
    toast.success('CSV exported successfully');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
          <p className="mt-4 text-muted-foreground">Loading responses...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background" data-testid="responses-view">
      {/* Header */}
      <div className="border-b border-border bg-gradient-to-r from-primary/10 via-background to-background">
        <div className="max-w-7xl mx-auto px-4 md:px-8 py-8">
          <Button
            variant="ghost"
            onClick={() => navigate('/')}
            className="mb-4"
            data-testid="back-btn"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to Dashboard
          </Button>
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl font-extrabold tracking-tight mb-2">
                {canvas?.client_name}
              </h1>
              <p className="text-lg text-muted-foreground">
                {responses.length} {responses.length === 1 ? 'response' : 'responses'} collected
              </p>
            </div>
            <Button
              onClick={handleExportCSV}
              disabled={responses.length === 0}
              data-testid="export-csv-btn"
            >
              <Download className="w-4 h-4 mr-2" />
              Export CSV
            </Button>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 md:px-8 py-8">
        {responses.length === 0 ? (
          <div className="canvas-card text-center py-12">
            <p className="text-xl font-semibold mb-2">No responses yet</p>
            <p className="text-muted-foreground">
              Share the canvas link to start collecting responses
            </p>
          </div>
        ) : (
          <div className="space-y-6">
            {responses.map((response, idx) => (
              <div key={response.id} className="canvas-card" data-testid={`response-${idx}`}>
                <div className="flex items-center justify-between mb-4 pb-4 border-b border-border">
                  <div>
                    <p className="font-semibold">Response #{idx + 1}</p>
                    <p className="text-sm text-muted-foreground flex items-center gap-2 mt-1">
                      <Calendar className="w-4 h-4" />
                      {new Date(response.updated_at).toLocaleString()}
                    </p>
                  </div>
                  <div className="text-sm text-muted-foreground">
                    {Object.keys(response.answers).length} questions answered
                  </div>
                </div>

                <div className="grid md:grid-cols-2 gap-4">
                  {Object.entries(response.answers).map(([qId, answer]) => (
                    <div key={qId} className="bg-secondary/30 rounded-lg p-4 border border-border">
                      <p className="text-sm font-semibold text-primary mb-2 uppercase">{qId}</p>
                      <p className="text-sm text-foreground">
                        {Array.isArray(answer) ? answer.join(', ') : answer || '(No answer)'}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};