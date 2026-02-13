import React from 'react';

export const CanvasFooter = ({ clientName, totalQuestions, totalPhases }) => {
  return (
    <footer className="border-t border-border mt-16 py-8 bg-background">
      <div className="max-w-4xl mx-auto px-4 md:px-8">
        <div className="text-center space-y-4">
          <div className="flex items-center justify-center gap-2 mb-4">
            <img 
              src="/assets/atliq-logo.png" 
              alt="AtliQ" 
              className="h-6 opacity-70"
            />
            <span className="text-sm text-muted-foreground font-medium">Powered by AtliQ Technologies</span>
          </div>
          
          <div className="flex items-center justify-center gap-2 text-sm text-muted-foreground">
            <span>© {new Date().getFullYear()} AtliQ Technologies</span>
            <span>×</span>
            <span>{clientName}</span>
            <span>•</span>
            <span>AI Strategy Canvas</span>
          </div>
          
          <div className="text-xs text-muted-foreground">
            {totalQuestions} strategic questions across {totalPhases} phases
          </div>
        </div>
      </div>
    </footer>
  );
};