import React, { useState, useEffect, useMemo } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { Plus, Eye, Trash2, Users, FileText, TrendingUp, Search, Circle, Link2, Check, Layers, LogOut, Shield } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { AppHeader } from '@/components/AppHeader';
import { useAuth } from '@/contexts/AuthContext';
import { toast } from 'sonner';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";

import { API } from '@/config/api';

export const Dashboard = () => {
  const navigate = useNavigate();
  const { user, isAuthenticated, logout, isSuperAdmin } = useAuth();
  const [canvases, setCanvases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [copiedId, setCopiedId] = useState(null);

  const copyShareLink = (canvasId) => {
    const url = `${window.location.origin}/canvas/${canvasId}`;
    navigator.clipboard.writeText(url).then(() => {
      setCopiedId(canvasId);
      toast.success('Shareable link copied to clipboard!');
      setTimeout(() => setCopiedId(null), 2000);
    }).catch(() => toast.error('Failed to copy link'));
  };

  useEffect(() => {
    loadCanvases();
    // Only poll when tab is visible
    const interval = setInterval(() => {
      if (!document.hidden) loadCanvases();
    }, 30000);
    return () => clearInterval(interval);
  }, []);

  const loadCanvases = async () => {
    try {
      const response = await axios.get(`${API}/canvases`);
      setCanvases(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Failed to load canvases:', error);
      toast.error('Failed to load canvases');
      setLoading(false);
    }
  };

  const handleDelete = async (canvasId) => {
    try {
      await axios.delete(`${API}/canvases/${canvasId}`);
      toast.success('Canvas deleted successfully');
      loadCanvases();
      setDeleteTarget(null);
    } catch (error) {
      console.error('Delete error:', error);
      toast.error('Failed to delete canvas');
    }
  };

  const filteredCanvases = useMemo(() =>
    canvases.filter(canvas =>
      canvas.client_name?.toLowerCase().includes(searchQuery.toLowerCase())
    ),
    [canvases, searchQuery]
  );

  const { totalResponses, totalQuestions, avgQuestions } = useMemo(() => {
    const responses = canvases.filter(c => c.has_response).length;
    const questions = canvases.reduce((sum, c) => sum + (c.question_count || 0), 0);
    const avg = canvases.length > 0 ? Math.round(questions / canvases.length) : 0;
    return { totalResponses: responses, totalQuestions: questions, avgQuestions: avg };
  }, [canvases]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center" data-testid="loading-state">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
          <p className="mt-4 text-muted-foreground">Loading canvases...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background" data-testid="dashboard">
      <AppHeader />

      {/* Header */}
      <div className="border-b border-border bg-gradient-to-r from-primary/10 via-background to-background">
        <div className="max-w-7xl mx-auto px-4 md:px-8 py-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight mb-2" data-testid="dashboard-title">
                Canvas Dashboard
              </h1>
              <p className="text-lg text-muted-foreground">
                {isAuthenticated
                  ? `Welcome, ${user?.name || user?.email}. Manage your strategy canvases.`
                  : 'Manage all your strategy canvases and client responses'}
              </p>
            </div>
            <div className="flex items-center gap-3">
              {isSuperAdmin && (
                <Button variant="outline" onClick={() => navigate('/admin/users')} data-testid="admin-users-btn">
                  <Shield className="w-4 h-4 mr-2" />
                  Manage Users
                </Button>
              )}
              <Button variant="outline" onClick={logout} data-testid="logout-btn">
                <LogOut className="w-4 h-4 mr-2" />
                Sign Out
              </Button>
              <Button
                onClick={() => navigate('/builder')}
                size="lg"
                className="bg-primary hover:bg-primary/90"
                data-testid="create-new-btn"
              >
                <Plus className="w-5 h-5 mr-2" />
                Create New Canvas
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 md:px-8 py-8">
        {/* Templates CTA */}
        <div className="mb-8 canvas-card bg-gradient-to-r from-primary/5 to-transparent border-primary/20" data-testid="templates-cta">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center">
                <Layers className="w-6 h-6 text-primary" />
              </div>
              <div>
                <h3 className="font-bold text-lg">Start from a Template</h3>
                <p className="text-sm text-muted-foreground">
                  SWOT Analysis, OKR Planning, Business Model Canvas, and more
                </p>
              </div>
            </div>
            <Button onClick={() => navigate('/templates')} variant="outline" data-testid="browse-templates-btn">
              <Layers className="w-4 h-4 mr-2" />
              Browse Templates
            </Button>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="canvas-card">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center">
                <FileText className="w-6 h-6 text-primary" />
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Total Canvases</p>
                <p className="text-2xl font-bold">{canvases.length}</p>
              </div>
            </div>
          </div>

          <div className="canvas-card">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-lg bg-emerald-500/10 flex items-center justify-center">
                <Users className="w-6 h-6 text-emerald-500" />
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Completed</p>
                <p className="text-2xl font-bold">{totalResponses}</p>
              </div>
            </div>
          </div>

          <div className="canvas-card">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-lg bg-blue-500/10 flex items-center justify-center">
                <TrendingUp className="w-6 h-6 text-blue-500" />
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Avg Questions</p>
                <p className="text-2xl font-bold">{avgQuestions}</p>
              </div>
            </div>
          </div>

          <div className="canvas-card">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-lg bg-amber-500/10 flex items-center justify-center">
                <Circle className="w-6 h-6 text-emerald-500 fill-emerald-500" />
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Active Now</p>
                <p className="text-2xl font-bold">{canvases.filter(c => c.is_online).length}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Search Bar */}
        <div className="mb-6">
          <div className="relative max-w-md">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-muted-foreground" />
            <input
              type="text"
              placeholder="Search canvases by client name..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-12 pr-4 py-3 bg-secondary/50 border border-border rounded-lg text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary/50 transition-all"
              data-testid="search-input"
            />
          </div>
        </div>

        {/* Canvas List */}
        {filteredCanvases.length === 0 ? (
          <div className="canvas-card text-center py-12">
            <FileText className="w-16 h-16 text-muted-foreground mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2">
              {searchQuery ? 'No canvases found' : 'No canvases yet'}
            </h3>
            <p className="text-muted-foreground mb-6">
              {searchQuery
                ? 'Try a different search term'
                : 'Create your first canvas to get started'}
            </p>
            {!searchQuery && (
              <div className="flex items-center justify-center gap-3">
                <Button onClick={() => navigate('/templates')} variant="outline" data-testid="empty-templates-btn">
                  <Layers className="w-4 h-4 mr-2" />
                  Start from Template
                </Button>
                <Button onClick={() => navigate('/builder')} data-testid="empty-state-create-btn">
                  <Plus className="w-4 h-4 mr-2" />
                  Create Canvas
                </Button>
              </div>
            )}
          </div>
        ) : (
          <div className="grid gap-6">
            {filteredCanvases.map((canvas) => (
              <div key={canvas.id} className="canvas-card hover:border-primary/50 transition-all" data-testid={`canvas-card-${canvas.id}`}>
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-xl font-bold" data-testid={`canvas-name-${canvas.id}`}>
                        {canvas.client_name}
                      </h3>

                      {canvas.is_online ? (
                        <div className="flex items-center gap-1.5 px-2 py-1 rounded-full bg-emerald-500/10">
                          <span className="relative flex h-2 w-2">
                            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                            <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                          </span>
                          <span className="text-xs font-medium text-emerald-500">Online</span>
                        </div>
                      ) : canvas.has_response ? (
                        <span className="px-2 py-1 rounded-full text-xs font-medium bg-blue-500/10 text-blue-500">
                          Completed
                        </span>
                      ) : (
                        <span className="px-2 py-1 rounded-full text-xs font-medium bg-muted text-muted-foreground">
                          Pending
                        </span>
                      )}
                    </div>
                    <p className="text-sm text-muted-foreground mb-4">
                      Created {new Date(canvas.created_at).toLocaleDateString('en-US', {
                        month: 'long',
                        day: 'numeric',
                        year: 'numeric'
                      })}
                      {canvas.last_activity && ` \u2022 Last activity ${new Date(canvas.last_activity).toLocaleTimeString('en-US', {
                        hour: '2-digit',
                        minute: '2-digit'
                      })}`}
                    </p>

                    <div className="flex items-center gap-6 text-sm">
                      <div className="flex items-center gap-2">
                        <FileText className="w-4 h-4 text-muted-foreground" />
                        <span className="text-muted-foreground">
                          {canvas.section_count || 0} phases, {canvas.question_count || 0} questions
                        </span>
                      </div>
                      {canvas.completion_percentage > 0 && (
                        <div className="flex items-center gap-2">
                          <TrendingUp className="w-4 h-4 text-muted-foreground" />
                          <span className="text-muted-foreground">
                            {canvas.completion_percentage}% complete
                          </span>
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <Button
                      variant="outline"
                      size="icon"
                      onClick={() => copyShareLink(canvas.id)}
                      data-testid={`copy-link-btn-${canvas.id}`}
                      title="Copy shareable link"
                    >
                      {copiedId === canvas.id ? <Check className="w-4 h-4 text-emerald-500" /> : <Link2 className="w-4 h-4" />}
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => navigate(`/canvas/${canvas.id}`)}
                      data-testid={`view-canvas-btn-${canvas.id}`}
                    >
                      <Eye className="w-4 h-4 mr-2" />
                      View Canvas
                    </Button>
                    <Button
                      variant="outline"
                      className="text-destructive hover:text-destructive"
                      onClick={() => setDeleteTarget(canvas)}
                      data-testid={`delete-btn-${canvas.id}`}
                    >
                      <Trash2 className="w-4 h-4" />
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Delete Confirmation Dialog */}
      <AlertDialog open={!!deleteTarget} onOpenChange={() => setDeleteTarget(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Delete Canvas?</AlertDialogTitle>
            <AlertDialogDescription>
              Are you sure you want to delete <strong>{deleteTarget?.client_name}</strong>?
              This will permanently delete the canvas and all associated responses.
              This action cannot be undone.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction
              onClick={() => handleDelete(deleteTarget.id)}
              className="bg-destructive hover:bg-destructive/90"
            >
              Delete
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
};
