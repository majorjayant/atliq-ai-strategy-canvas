import React from 'react';
import { useReactFlow } from '@xyflow/react';
import { ZoomIn, ZoomOut, Maximize, Map, Flame } from 'lucide-react';
import { Button } from '@/components/ui/button';

const heatModes = [
  { value: 'none', label: 'Off' },
  { value: 'completion', label: 'Completion' },
];

export const CanvasToolbar = ({ showMinimap, onToggleMinimap, heatMode, onHeatModeChange }) => {
  const { zoomIn, zoomOut, fitView } = useReactFlow();

  const cycleHeatMode = () => {
    if (!onHeatModeChange) return;
    const idx = heatModes.findIndex((m) => m.value === heatMode);
    const next = heatModes[(idx + 1) % heatModes.length];
    onHeatModeChange(next.value);
  };

  return (
    <div className="absolute bottom-4 left-4 z-10 flex items-center gap-1 bg-card border border-border rounded-lg shadow-md p-1">
      <Button variant="ghost" size="icon" className="h-8 w-8" onClick={() => zoomIn()}>
        <ZoomIn className="w-4 h-4" />
      </Button>
      <Button variant="ghost" size="icon" className="h-8 w-8" onClick={() => zoomOut()}>
        <ZoomOut className="w-4 h-4" />
      </Button>
      <Button variant="ghost" size="icon" className="h-8 w-8" onClick={() => fitView({ padding: 0.1 })}>
        <Maximize className="w-4 h-4" />
      </Button>
      <div className="w-px h-5 bg-border mx-0.5" />
      <Button
        variant={showMinimap ? 'secondary' : 'ghost'}
        size="icon"
        className="h-8 w-8"
        onClick={onToggleMinimap}
      >
        <Map className="w-4 h-4" />
      </Button>
      {onHeatModeChange && (
        <Button
          variant={heatMode !== 'none' ? 'secondary' : 'ghost'}
          size="icon"
          className="h-8 w-8"
          onClick={cycleHeatMode}
          title={`Heatmap: ${heatModes.find((m) => m.value === heatMode)?.label || 'Off'}`}
        >
          <Flame className="w-4 h-4" />
        </Button>
      )}
    </div>
  );
};
