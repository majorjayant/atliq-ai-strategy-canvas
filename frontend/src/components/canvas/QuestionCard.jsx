import React from 'react';
import * as LucideIcons from 'lucide-react';
import { DynamicInput } from './DynamicInput';

const QuestionCardInner = ({ question, value, onChange, onFocus, readOnly = false }) => {
  const IconComponent = LucideIcons[question.icon] || LucideIcons.HelpCircle;

  return (
    <div data-testid={`question-inner-${question.id}`} onFocus={onFocus}>
      <div className="flex items-start gap-3 mb-3">
        <IconComponent className="w-5 h-5 text-primary flex-shrink-0 mt-1" />
        <div className="flex-1">
          <label className="text-sm font-semibold uppercase tracking-wide block" data-testid={`question-label-${question.id}`}>
            {question.id.toUpperCase()} · {question.label}
          </label>
        </div>
      </div>

      <p className="text-sm text-muted-foreground mb-4" data-testid={`question-description-${question.id}`}>
        {question.description}
      </p>

      <DynamicInput
        question={question}
        value={value}
        onChange={onChange}
        readOnly={readOnly}
      />

      {question.reasoning && (
        <div className="mt-6 snapshot-card" data-testid={`question-reasoning-${question.id}`}>
          <div className="flex items-start gap-2">
            <LucideIcons.Lightbulb className="w-4 h-4 text-primary flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-xs uppercase tracking-widest text-muted-foreground mb-1 font-medium">Reasoning</p>
              <p className="text-sm text-foreground/90">{question.reasoning}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export const QuestionCard = React.memo(QuestionCardInner);
