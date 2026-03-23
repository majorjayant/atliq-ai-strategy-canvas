import React, { memo } from 'react';
import { QuestionCard } from './QuestionCard';

function QuestionNodeInner({ data }) {
  const { question, value, onChange, onFocus, readOnly } = data;

  return (
    <div className="bg-card border border-border rounded-lg p-4 shadow-sm" style={{ width: '100%' }}>
      <QuestionCard
        question={question}
        value={value}
        onChange={onChange}
        onFocus={onFocus}
        readOnly={readOnly}
      />
    </div>
  );
}

export const QuestionNode = memo(QuestionNodeInner);
