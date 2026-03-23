import { useMemo } from 'react';

const COL_WIDTH = 460;   // 400px card + 60px gap
const MAX_COLS = 3;
const SECTION_WIDTH = 400;
const Q_HEIGHT = 220;
const SECTION_HEADER_HEIGHT = 120;
const GAP_Y = 60;
const Q_GAP = 12;
const Q_OFFSET_X = 20;
const Q_OFFSET_Y = SECTION_HEADER_HEIGHT + 10;
const Q_WIDTH = 360;

/**
 * Convert canvas config sections into React Flow nodes + edges.
 * Uses section.layout if present (from AI), otherwise computes a grid layout.
 */
export function useSpatialLayout(config, state, updateField, sendTyping, readOnly) {
  return useMemo(() => {
    if (!config || !config.sections) return { nodes: [], edges: [] };

    const nodes = [];
    const edges = [];

    // Compute fallback layout for sections without positions
    let yCursor = 0;
    let rowMaxH = 0;

    config.sections.forEach((section, sIdx) => {
      const qCount = section.questions?.length || 0;
      const sectionHeight = SECTION_HEADER_HEIGHT + qCount * (Q_HEIGHT + Q_GAP) + 40;

      // Use saved layout or compute grid position
      let sx, sy, sw, sh;
      if (section.layout && typeof section.layout.x === 'number') {
        sx = section.layout.x;
        sy = section.layout.y;
        sw = section.layout.width || SECTION_WIDTH;
        sh = section.layout.height || sectionHeight;
      } else {
        const col = sIdx % MAX_COLS;
        if (col === 0 && sIdx > 0) {
          yCursor += rowMaxH + GAP_Y;
          rowMaxH = 0;
        }
        sx = col * COL_WIDTH;
        sy = yCursor;
        sw = SECTION_WIDTH;
        sh = sectionHeight;
        rowMaxH = Math.max(rowMaxH, sh);
      }

      // Section group node
      nodes.push({
        id: section.id,
        type: 'section',
        position: { x: sx, y: sy },
        data: { section },
        style: { width: sw, height: sh },
        draggable: !readOnly,
      });

      // Question nodes inside the section
      (section.questions || []).forEach((question, qIdx) => {
        const qId = question.id;
        nodes.push({
          id: qId,
          type: 'question',
          position: { x: Q_OFFSET_X, y: Q_OFFSET_Y + qIdx * (Q_HEIGHT + Q_GAP) },
          parentId: section.id,
          extent: 'parent',
          draggable: false,
          data: {
            question,
            value: state?.[qId] ?? '',
            onChange: updateField,
            onFocus: sendTyping ? () => sendTyping(qId) : undefined,
            readOnly: readOnly || false,
          },
          style: { width: Q_WIDTH },
        });
      });
    });

    return { nodes, edges };
  }, [config, state, updateField, sendTyping, readOnly]);
}
