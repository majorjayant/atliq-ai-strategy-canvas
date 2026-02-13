import React from 'react';
import * as LucideIcons from 'lucide-react';

export const SectionHeader = ({ section }) => {
  const badgeColorClass = `section-badge-${section.color}`;
  
  return (
    <div className="animate-fade-up" data-testid={`section-${section.id}`}>
      <div className={badgeColorClass}>
        <span className="text-xs font-semibold uppercase tracking-wider">
          Phase {section.phase}
        </span>
      </div>
      
      <h2 className="text-3xl md:text-4xl font-bold tracking-tight mt-4" data-testid={`section-title-${section.id}`}>
        {section.title}
      </h2>
      
      {section.description && (
        <p className="text-lg text-muted-foreground mt-2 max-w-2xl" data-testid={`section-description-${section.id}`}>
          {section.description}
        </p>
      )}
    </div>
  );
};