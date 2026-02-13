import React from 'react';
import { Users, Check, Loader2 } from 'lucide-react';
import { Progress } from '@/components/ui/progress';

export const ProgressBar = ({ percentage, isSaving, onlineCount = 1 }) => {
  return (
    <div className="fixed top-0 left-0 right-0 z-50 bg-background/80 backdrop-blur-md border-b border-border" data-testid="progress-bar">
      <div className="max-w-4xl mx-auto px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-4 flex-1">
          <span className="text-sm text-muted-foreground font-medium">Progress</span>
          <div className="flex-1 max-w-xs">
            <Progress value={percentage} className="h-1" data-testid="progress-bar-fill" />
          </div>
          <span className="text-sm font-semibold text-foreground" data-testid="progress-percentage">{percentage}%</span>
        </div>
        
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2" data-testid="online-indicator">
            <div className="relative">
              <span className="flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
              </span>
            </div>
            <Users className="w-4 h-4 text-muted-foreground" />
            <span className="text-sm text-muted-foreground">{onlineCount} online</span>
          </div>
          
          <div className="flex items-center gap-2" data-testid="save-status">
            {isSaving ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin text-primary" />
                <span className="text-sm text-muted-foreground">Saving...</span>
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
  );
};