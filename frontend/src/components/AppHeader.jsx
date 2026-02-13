import React from 'react';
import { useNavigate } from 'react-router-dom';

export const AppHeader = ({ showBackToDashboard = false }) => {
  const navigate = useNavigate();

  return (
    <header className="border-b border-border bg-background/95 backdrop-blur-sm sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 md:px-8 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <img 
            src="/assets/atliq-logo.png" 
            alt="AtliQ Technologies" 
            className="h-8 cursor-pointer hover:opacity-80 transition-opacity"
            onClick={() => navigate('/')}
          />
          <span className="text-xl font-bold text-foreground/90">AtliQ</span>
          <span className="text-sm text-muted-foreground">technologies</span>
        </div>
        
        {showBackToDashboard && (
          <button
            onClick={() => navigate('/')}
            className="text-sm text-muted-foreground hover:text-foreground transition-colors"
            data-testid="back-to-dashboard-btn"
          >
            ← Back to Dashboard
          </button>
        )}
      </div>
    </header>
  );
};