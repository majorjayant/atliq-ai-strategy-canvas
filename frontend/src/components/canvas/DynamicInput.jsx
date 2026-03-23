import React, { useState } from 'react';
import { Textarea } from '@/components/ui/textarea';
import { Slider } from '@/components/ui/slider';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Check, X, Plus, Calendar } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover';

/* ─── Read-Only Display ─── */
const ReadOnlyValue = ({ value, question }) => {
  if (!value || (Array.isArray(value) && value.length === 0)) {
    return <p className="text-sm text-muted-foreground/60 italic" data-testid="empty-answer">No answer provided</p>;
  }

  if (Array.isArray(value)) {
    return (
      <div className="flex flex-wrap gap-2" data-testid="readonly-multi">
        {value.map((v, i) => (
          <span key={i} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-primary/10 border border-primary/20 text-sm text-primary font-medium">
            <Check className="w-3 h-3" />{v}
          </span>
        ))}
      </div>
    );
  }

  if (question.componentType === 'slider' || question.componentType === 'likert') {
    const cfg = question.sliderConfig || {};
    return (
      <div className="flex items-center gap-3">
        <span className="text-lg font-bold text-primary">{value}</span>
        {cfg.unit && <span className="text-sm text-muted-foreground">{cfg.unit}</span>}
        {cfg.labels && cfg.labels[String(value)] && (
          <span className="text-sm text-muted-foreground">— {cfg.labels[String(value)]}</span>
        )}
      </div>
    );
  }

  if (question.componentType === 'radio-card' || question.componentType === 'dropdown') {
    return (
      <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-primary/10 border border-primary/20 text-sm text-primary font-medium">
        <Check className="w-3 h-3" />{value}
      </span>
    );
  }

  return <p className="text-sm text-foreground/90 leading-relaxed whitespace-pre-wrap" data-testid="readonly-text">{value}</p>;
};

/* ─── Tagify Input ─── */
const TagifyInput = ({ question, value, onChange }) => {
  const [inputVal, setInputVal] = useState('');
  const tags = Array.isArray(value) ? value : [];
  const suggestions = question.options || [];

  const addTag = (tag) => {
    const trimmed = tag.trim();
    if (trimmed && !tags.includes(trimmed)) {
      onChange(question.id, [...tags, trimmed]);
    }
    setInputVal('');
  };

  const removeTag = (tag) => {
    onChange(question.id, tags.filter(t => t !== tag));
  };

  return (
    <div data-testid={`tagify-${question.id}`}>
      <div className="flex flex-wrap gap-2 mb-3">
        {tags.map((tag, i) => (
          <span key={i} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-primary/10 border border-primary/20 text-sm text-primary font-medium group">
            {tag}
            <button onClick={() => removeTag(tag)} className="opacity-60 hover:opacity-100 transition-opacity" data-testid={`tag-remove-${i}`}>
              <X className="w-3 h-3" />
            </button>
          </span>
        ))}
      </div>
      <div className="flex gap-2">
        <input
          type="text"
          value={inputVal}
          onChange={(e) => setInputVal(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ',') { e.preventDefault(); addTag(inputVal); }}}
          placeholder={question.placeholder || 'Type and press Enter to add...'}
          className="input-canvas flex-1"
          data-testid={`tagify-input-${question.id}`}
        />
        <Button size="sm" variant="outline" onClick={() => addTag(inputVal)} disabled={!inputVal.trim()} data-testid={`tagify-add-${question.id}`}>
          <Plus className="w-4 h-4" />
        </Button>
      </div>
      {suggestions.length > 0 && (
        <div className="flex flex-wrap gap-1.5 mt-3">
          <span className="text-xs text-muted-foreground mr-1 self-center">Suggestions:</span>
          {suggestions.filter(s => !tags.includes(s)).map((s, i) => (
            <button key={i} onClick={() => addTag(s)} className="tag-chip text-xs hover:bg-primary/10" data-testid={`tagify-suggestion-${question.id}-${i}`}>
              + {s}
            </button>
          ))}
        </div>
      )}
    </div>
  );
};

/* ─── Slider Input ─── */
const SliderInput = ({ question, value, onChange }) => {
  const cfg = question.sliderConfig || {};
  const min = cfg.min ?? 0;
  const max = cfg.max ?? 100;
  const step = cfg.step ?? 1;
  const unit = cfg.unit || '';
  const labels = cfg.labels || {};
  const numVal = typeof value === 'number' ? value : (min + max) / 2;

  return (
    <div className="space-y-4" data-testid={`slider-${question.id}`}>
      <div className="flex justify-between items-center">
        <span className="text-2xl font-bold text-primary">{numVal}{unit}</span>
        {labels[String(numVal)] && <span className="text-sm text-muted-foreground">{labels[String(numVal)]}</span>}
      </div>
      <Slider
        value={[numVal]}
        min={min}
        max={max}
        step={step}
        onValueChange={([v]) => onChange(question.id, v)}
        className="py-2"
        data-testid={`slider-track-${question.id}`}
      />
      <div className="flex justify-between text-xs text-muted-foreground">
        <span>{cfg.minLabel || min}{unit}</span>
        <span>{cfg.maxLabel || max}{unit}</span>
      </div>
      {Object.keys(labels).length > 0 && (
        <div className="flex justify-between text-xs text-muted-foreground px-1">
          {Object.entries(labels).map(([k, v]) => (
            <span key={k} className={numVal === Number(k) ? 'text-primary font-semibold' : ''}>{v}</span>
          ))}
        </div>
      )}
    </div>
  );
};

/* ─── Dropdown Select ─── */
const DropdownInput = ({ question, value, onChange }) => {
  const options = question.options || [];
  return (
    <div data-testid={`dropdown-${question.id}`}>
      <Select value={value || ''} onValueChange={(v) => onChange(question.id, v)}>
        <SelectTrigger className="input-canvas w-full" data-testid={`dropdown-trigger-${question.id}`}>
          <SelectValue placeholder={question.placeholder || 'Select an option...'} />
        </SelectTrigger>
        <SelectContent>
          {options.map((opt, i) => (
            <SelectItem key={i} value={opt} data-testid={`dropdown-option-${question.id}-${i}`}>{opt}</SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
};

/* ─── Date Range Input ─── */
const DateRangeInput = ({ question, value, onChange }) => {
  const current = typeof value === 'string' ? value : '';
  return (
    <div className="space-y-3" data-testid={`date-range-${question.id}`}>
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="text-xs text-muted-foreground mb-1 block">Start Date</label>
          <input
            type="date"
            value={current.split(' to ')[0] || ''}
            onChange={(e) => {
              const end = current.split(' to ')[1] || '';
              onChange(question.id, end ? `${e.target.value} to ${end}` : e.target.value);
            }}
            className="input-canvas w-full"
            data-testid={`date-start-${question.id}`}
          />
        </div>
        <div>
          <label className="text-xs text-muted-foreground mb-1 block">End Date</label>
          <input
            type="date"
            value={current.split(' to ')[1] || ''}
            onChange={(e) => {
              const start = current.split(' to ')[0] || '';
              onChange(question.id, start ? `${start} to ${e.target.value}` : `to ${e.target.value}`);
            }}
            className="input-canvas w-full"
            data-testid={`date-end-${question.id}`}
          />
        </div>
      </div>
    </div>
  );
};

/* ─── Likert Scale ─── */
const LikertInput = ({ question, value, onChange }) => {
  const cfg = question.sliderConfig || {};
  const min = cfg.min ?? 1;
  const max = cfg.max ?? 5;
  const labels = cfg.labels || {};
  const numVal = typeof value === 'number' ? value : null;

  const steps = [];
  for (let i = min; i <= max; i++) steps.push(i);

  return (
    <div className="space-y-3" data-testid={`likert-${question.id}`}>
      <div className="flex gap-2 justify-between">
        {steps.map((step) => (
          <button
            key={step}
            onClick={() => onChange(question.id, step)}
            className={`flex-1 py-3 px-2 rounded-lg border text-sm font-medium transition-all ${
              numVal === step
                ? 'bg-primary text-primary-foreground border-primary shadow-md'
                : 'bg-secondary/50 text-muted-foreground border-border hover:border-primary/40 hover:text-foreground'
            }`}
            data-testid={`likert-step-${question.id}-${step}`}
          >
            {step}
          </button>
        ))}
      </div>
      {(labels[String(min)] || labels[String(max)]) && (
        <div className="flex justify-between text-xs text-muted-foreground">
          <span>{labels[String(min)] || ''}</span>
          <span>{labels[String(max)] || ''}</span>
        </div>
      )}
    </div>
  );
};

/* ─── Main DynamicInput ─── */
export const DynamicInput = ({ question, value, onChange, readOnly = false }) => {
  const handleChange = (id, newValue) => onChange(id, newValue);
  const hasOptions = question.options && question.options.length > 0;

  if (readOnly) {
    return <ReadOnlyValue value={value} question={question} />;
  }

  // Tagify
  if (question.componentType === 'tagify') {
    return <TagifyInput question={question} value={value} onChange={handleChange} />;
  }

  // Slider
  if (question.componentType === 'slider') {
    return <SliderInput question={question} value={value} onChange={handleChange} />;
  }

  // Likert
  if (question.componentType === 'likert') {
    return <LikertInput question={question} value={value} onChange={handleChange} />;
  }

  // Date Range
  if (question.componentType === 'date-range') {
    return <DateRangeInput question={question} value={value} onChange={handleChange} />;
  }

  // Dropdown - needs options
  if (question.componentType === 'dropdown' && hasOptions) {
    return <DropdownInput question={question} value={value} onChange={handleChange} />;
  }

  // Radio Card - needs options
  if (question.componentType === 'radio-card' && hasOptions) {
    return (
      <div role="radiogroup" aria-label={question.label} className="grid grid-cols-1 gap-3" data-testid={`radio-group-${question.id}`}>
        {question.options.map((option, idx) => {
          const optionValue = typeof option === 'string' ? option : option.value;
          const optionLabel = typeof option === 'string' ? option : option.label;
          const optionDesc = typeof option === 'object' ? option.description : null;
          const isActive = value === optionValue;
          return (
            <div
              key={idx}
              role="radio"
              aria-checked={isActive}
              tabIndex={0}
              className={`toggle-card ${isActive ? 'active' : ''}`}
              onClick={() => handleChange(question.id, isActive ? '' : optionValue)}
              onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); handleChange(question.id, isActive ? '' : optionValue); } }}
              data-testid={`radio-option-${question.id}-${idx}`}
            >
              <div className="flex items-start gap-3">
                <div className={`w-4 h-4 rounded-full border-2 flex-shrink-0 mt-1 transition-all ${isActive ? 'border-primary bg-primary' : 'border-border'}`}>
                  {isActive && <div className="w-full h-full rounded-full bg-white scale-50"></div>}
                </div>
                <div className="flex-1">
                  <p className="text-sm font-medium">{optionLabel}</p>
                  {optionDesc && <p className="text-xs text-muted-foreground mt-1">{optionDesc}</p>}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    );
  }

  // Multi-Select - needs options
  if (question.componentType === 'multi-select' && hasOptions) {
    const selectedValues = Array.isArray(value) ? value : [];
    return (
      <div className="flex flex-wrap gap-2" data-testid={`multi-select-${question.id}`}>
        {question.options.map((option, idx) => {
          const isSelected = selectedValues.includes(option);
          return (
            <button key={idx} type="button" className={`tag-chip ${isSelected ? 'active' : ''}`}
              onClick={() => handleChange(question.id, isSelected ? selectedValues.filter(v => v !== option) : [...selectedValues, option])}
              data-testid={`multi-select-option-${question.id}-${idx}`}>
              {isSelected && <Check className="w-3 h-3 inline mr-1" />}{option}
            </button>
          );
        })}
      </div>
    );
  }

  // Default: Textarea (also fallback for any type missing options)
  return (
    <Textarea
      value={value || ''}
      onChange={(e) => handleChange(question.id, e.target.value)}
      placeholder={question.placeholder}
      className="textarea-canvas"
      style={{ minHeight: `${question.minHeight || 100}px` }}
      data-testid={`input-${question.id}`}
    />
  );
};
