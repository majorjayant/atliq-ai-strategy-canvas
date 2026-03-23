import React, { useState, useEffect, useCallback, useRef, useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import {
  ReactFlow,
  MiniMap,
  Background,
  applyNodeChanges,
  ReactFlowProvider,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { FileText, Presentation, List, Link2, Check, Sparkles, Users } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { AppHeader } from '@/components/AppHeader';
import { toast } from 'sonner';
import { useCollaborativeCanvas } from '@/hooks/useCollaborativeCanvas';
import { useSpatialLayout } from '@/hooks/useSpatialLayout';
import { SectionNode } from '@/components/canvas/SectionNode';
import { QuestionNode } from '@/components/canvas/QuestionNode';
import { CanvasToolbar } from '@/components/canvas/CanvasToolbar';
import { RelationEdge } from '@/components/canvas/RelationEdge';
import { CursorOverlay } from '@/components/canvas/CursorOverlay';

import { API, BACKEND_URL } from '@/config/api';

const nodeTypes = { section: SectionNode, question: QuestionNode };
const edgeTypes = { relation: RelationEdge };

function SpatialCanvasInner() {
  const { canvasId } = useParams();
  const navigate = useNavigate();

  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showMinimap, setShowMinimap] = useState(true);
  const [linkCopied, setLinkCopied] = useState(false);
  const [nodes, setNodes] = useState([]);
  const [heatMode, setHeatMode] = useState('none');
  const saveTimeoutRef = useRef(null);

  // Reuse the same collaborative hook as CanvasEngine
  const {
    state,
    updateField,
    sendTyping,
    isSaving,
    getCompletionPercentage,
    onlineCount,
    typingFields,
    myUserId,
    wsConnected,
  } = useCollaborativeCanvas(canvasId, '');

  // Load canvas config
  useEffect(() => {
    if (!canvasId) return;
    const loadCanvas = async () => {
      try {
        const res = await axios.get(`${API}/canvases/${canvasId}`);
        setConfig(res.data.config || res.data);
      } catch (err) {
        console.error('Failed to load canvas:', err);
        toast.error('Failed to load canvas');
      } finally {
        setLoading(false);
      }
    };
    loadCanvas();
  }, [canvasId]);

  // Compute layout from config
  const { nodes: layoutNodes } = useSpatialLayout(config, state, updateField, sendTyping, false);

  // Sync layout nodes into local state, enriched with heatmap data
  useEffect(() => {
    if (layoutNodes.length === 0) return;

    // Compute per-section completion for heatmap
    const enriched = layoutNodes.map((node) => {
      if (node.type !== 'section') return node;
      const section = node.data.section;
      const questions = section.questions || [];
      const answered = questions.filter((q) => {
        const v = state?.[q.id];
        return v && (!Array.isArray(v) || v.length > 0);
      }).length;
      const pct = questions.length > 0 ? Math.round((answered / questions.length) * 100) : 0;
      return {
        ...node,
        data: { ...node.data, heatMode, completionPct: pct },
      };
    });
    setNodes(enriched);
  }, [layoutNodes, heatMode, state]);

  // Handle node drag/resize
  const onNodesChange = useCallback((changes) => {
    setNodes((nds) => applyNodeChanges(changes, nds));

    // Debounce save layout on position changes
    const posChanges = changes.filter((c) => c.type === 'position' && c.dragging === false);
    if (posChanges.length > 0) {
      if (saveTimeoutRef.current) clearTimeout(saveTimeoutRef.current);
      saveTimeoutRef.current = setTimeout(() => {
        saveLayout();
      }, 1000);
    }
  }, []);

  // Persist layout to backend
  const saveLayout = useCallback(async () => {
    if (!canvasId) return;
    try {
      const token = localStorage.getItem('auth_token');
      if (!token) return; // Can't save without auth

      const sectionLayouts = {};
      nodes.forEach((n) => {
        if (n.type === 'section') {
          sectionLayouts[n.id] = {
            x: Math.round(n.position.x),
            y: Math.round(n.position.y),
            width: n.style?.width || 400,
            height: n.style?.height || 500,
          };
        }
      });

      await axios.put(
        `${API}/canvases/${canvasId}/layout`,
        { sections: sectionLayouts },
        { headers: { Authorization: `Bearer ${token}` } }
      );
    } catch (err) {
      // Silent fail — layout save is non-critical
      console.warn('Failed to save layout:', err);
    }
  }, [canvasId, nodes]);

  const totalQuestions = useMemo(() => {
    if (!config?.sections) return 0;
    return config.sections.reduce((sum, s) => sum + (s.questions?.length || 0), 0);
  }, [config]);

  const completionPct = getCompletionPercentage(totalQuestions);

  // Build edges from critic-identified relationships
  const flowEdges = useMemo(() => {
    const metaEdges = config?.metadata?.edges || [];
    return metaEdges.map((e, idx) => ({
      id: `edge-${idx}`,
      source: e.source,
      target: e.target,
      type: 'relation',
      data: { label: e.label },
      markerEnd: { type: 'arrowclosed', color: 'hsl(var(--primary))' },
    }));
  }, [config]);

  const copyShareLink = () => {
    navigator.clipboard.writeText(window.location.href.replace('/spatial', ''));
    setLinkCopied(true);
    toast.success('Link copied!');
    setTimeout(() => setLinkCopied(false), 2000);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
      </div>
    );
  }

  if (!config) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <p className="text-muted-foreground">Canvas not found</p>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col bg-background">
      {/* Header */}
      <div className="border-b border-border bg-background/80 backdrop-blur-md z-20 px-4 py-2">
        <div className="flex items-center justify-between max-w-full">
          <div className="flex items-center gap-3">
            <Sparkles className="w-5 h-5 text-primary" />
            <h1 className="text-lg font-bold truncate max-w-xs">
              {config.clientName || 'Strategy Canvas'}
            </h1>
            <span className="text-xs text-muted-foreground">
              {completionPct}% complete
            </span>
          </div>

          <div className="flex items-center gap-2">
            {/* Online indicator */}
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Users className="w-3.5 h-3.5" />
              <span>{onlineCount}</span>
              {wsConnected && <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />}
            </div>

            {/* Save indicator */}
            {isSaving && (
              <span className="text-xs text-muted-foreground animate-pulse">Saving...</span>
            )}

            {/* Actions */}
            <Button onClick={copyShareLink} variant="ghost" size="sm">
              {linkCopied ? <Check className="w-3.5 h-3.5" /> : <Link2 className="w-3.5 h-3.5" />}
            </Button>
            <Button
              onClick={() => navigate(`/canvas/${canvasId}`)}
              variant="outline"
              size="sm"
            >
              <List className="w-3.5 h-3.5 mr-1.5" />
              Form View
            </Button>
            <Button
              onClick={() => window.open(`${BACKEND_URL}/api/canvases/${canvasId}/export/pdf`, '_blank')}
              variant="ghost"
              size="sm"
            >
              <FileText className="w-3.5 h-3.5" />
            </Button>
            <Button
              onClick={() => window.open(`${BACKEND_URL}/api/canvases/${canvasId}/export/pptx`, '_blank')}
              variant="ghost"
              size="sm"
            >
              <Presentation className="w-3.5 h-3.5" />
            </Button>
          </div>
        </div>
      </div>

      {/* Canvas */}
      <div className="flex-1 relative">
        <CursorOverlay typingFields={typingFields} myUserId={myUserId} />
        <ReactFlow
          nodes={nodes}
          edges={flowEdges}
          onNodesChange={onNodesChange}
          nodeTypes={nodeTypes}
          edgeTypes={edgeTypes}
          fitView
          fitViewOptions={{ padding: 0.15 }}
          minZoom={0.1}
          maxZoom={2}
          proOptions={{ hideAttribution: true }}
          className="bg-background"
        >
          <Background color="hsl(var(--border))" gap={20} size={1} />
          {showMinimap && (
            <MiniMap
              nodeColor={(n) => {
                if (n.type === 'section') return 'hsl(var(--primary))';
                return 'hsl(var(--muted))';
              }}
              maskColor="rgba(0,0,0,0.1)"
              className="!bg-card !border-border"
            />
          )}
          <CanvasToolbar
            showMinimap={showMinimap}
            onToggleMinimap={() => setShowMinimap(!showMinimap)}
            heatMode={heatMode}
            onHeatModeChange={setHeatMode}
          />
        </ReactFlow>
      </div>
    </div>
  );
}

export const SpatialCanvas = () => (
  <ReactFlowProvider>
    <SpatialCanvasInner />
  </ReactFlowProvider>
);
