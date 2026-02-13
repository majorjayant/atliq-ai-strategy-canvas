import React from 'react';
import { Textarea } from '@/components/ui/textarea';
import { Check } from 'lucide-react';

const ReadOnlyValue = ({ value, type = 'text' }) => {
  if (!value || (Array.isArray(value) && value.length === 0)) {
    return (
      <p className="text-sm text-muted-foreground/60 italic" data-testid="empty-answer">
        No answer provided
      </p>
    );
  }

  if (Array.isArray(value)) {
    return (
      <div className="flex flex-wrap gap-2" data-testid="readonly-multi">
        {value.map((v, i) => (
          <span key={i} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-primary/10 border border-primary/20 text-sm text-primary font-medium">
            <Check className="w-3 h-3" />
            {v}
          </span>
        ))}
      </div>
    );
  }

  if (type === 'radio') {
    return (
      <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-primary/10 border border-primary/20 text-sm text-primary font-medium">
        <Check className="w-3 h-3" />
        {value}
      </span>
    );
  }

  return (
    <p className="text-sm text-foreground/90 leading-relaxed whitespace-pre-wrap" data-testid="readonly-text">
      {value}
    </p>
  );
};

export const DynamicInput = ({ question, value, onChange, readOnly = false }) => {
  const handleChange = (newValue) => {
    onChange(question.id, newValue);
  };

  // Read-only display
  if (readOnly) {
    const type = question.componentType === 'radio-card' ? 'radio' : 'text';
    return <ReadOnlyValue value={value} type={type} />;
  }

  // Textarea component
  if (question.componentType === 'textarea') {
    return (
      <Textarea
        value={value || ''}
        onChange={(e) => handleChange(e.target.value)}
        placeholder={question.placeholder}
        className="textarea-canvas"
        style={{ minHeight: `${question.minHeight || 100}px` }}
        data-testid={`input-${question.id}`}
      />
    );
  }

  // Radio Card (Single Select)
  if (question.componentType === 'radio-card') {
    return (
      <div className="grid grid-cols-1 gap-3" data-testid={`radio-group-${question.id}`}>
        {question.options && question.options.map((option, idx) => {
          const optionValue = typeof option === 'string' ? option : option.value;
          const optionLabel = typeof option === 'string' ? option : option.label;
          const optionDesc = typeof option === 'object' ? option.description : null;
          const isActive = value === optionValue;
          
          return (
            <div
              key={idx}
              className={`toggle-card ${isActive ? 'active' : ''}`}
              onClick={() => handleChange(optionValue)}
              data-testid={`radio-option-${question.id}-${idx}`}
            >
              <div className="flex items-start gap-3">
                <div className={`w-4 h-4 rounded-full border-2 flex-shrink-0 mt-1 transition-all ${
                  isActive ? 'border-primary bg-primary' : 'border-border'
                }`}>
                  {isActive && (
                    <div className="w-full h-full rounded-full bg-white scale-50"></div>
                  )}
                </div>
                <div className="flex-1">
                  <p className="text-sm font-medium">{optionLabel}</p>
                  {optionDesc && (
                    <p className="text-xs text-muted-foreground mt-1">{optionDesc}</p>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    );
  }

  // Multi-Select (Tag Chips)
  if (question.componentType === 'multi-select') {
    const selectedValues = Array.isArray(value) ? value : [];
    
    return (
      <div className="flex flex-wrap gap-2" data-testid={`multi-select-${question.id}`}>
        {question.options && question.options.map((option, idx) => {
          const isSelected = selectedValues.includes(option);
          
          return (
            <button
              key={idx}
              type="button"
              className={`tag-chip ${isSelected ? 'active' : ''}`}
              onClick={() => {
                if (isSelected) {
                  handleChange(selectedValues.filter(v => v !== option));
                } else {
                  handleChange([...selectedValues, option]);
                }
              }}
              data-testid={`multi-select-option-${question.id}-${idx}`}
            >
              {option}
            </button>
          );
        })}
      </div>
    );
  }

  // Default fallback
  return (
    <input
      type="text"
      value={value || ''}
      onChange={(e) => handleChange(e.target.value)}
      placeholder={question.placeholder}
      className="input-canvas w-full"
      data-testid={`input-${question.id}`}
    />
  );
};
