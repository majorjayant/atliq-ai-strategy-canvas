import React, { memo } from 'react';

const colorMap = {
  blue: { bg: 'rgba(59, 130, 246, 0.08)', border: 'rgba(59, 130, 246, 0.3)', badge: 'bg-blue-500/20 text-blue-400' },
  purple: { bg: 'rgba(168, 85, 247, 0.08)', border: 'rgba(168, 85, 247, 0.3)', badge: 'bg-purple-500/20 text-purple-400' },
  green: { bg: 'rgba(34, 197, 94, 0.08)', border: 'rgba(34, 197, 94, 0.3)', badge: 'bg-emerald-500/20 text-emerald-400' },
  amber: { bg: 'rgba(245, 158, 11, 0.08)', border: 'rgba(245, 158, 11, 0.3)', badge: 'bg-amber-500/20 text-amber-400' },
};

/**
 * Compute heatmap border color from a 0-100 percentage.
 * Red (0%) → Yellow (50%) → Green (100%)
 */
function heatmapColor(pct) {
  if (pct == null) return null;
  const clamped = Math.max(0, Math.min(100, pct));
  if (clamped < 50) {
    // Red → Yellow
    const ratio = clamped / 50;
    const r = 239;
    const g = Math.round(68 + ratio * (189 - 68));
    const b = 68;
    return `rgba(${r}, ${g}, ${b}, 0.6)`;
  }
  // Yellow → Green
  const ratio = (clamped - 50) / 50;
  const r = Math.round(239 - ratio * (239 - 34));
  const g = Math.round(189 + ratio * (197 - 189));
  const b = Math.round(68 + ratio * (94 - 68));
  return `rgba(${r}, ${g}, ${b}, 0.6)`;
}

function SectionNodeInner({ data }) {
  const { section, heatMode, completionPct } = data;
  const colors = colorMap[section.color] || colorMap.blue;

  // Apply heatmap override if active
  let borderColor = colors.border;
  if (heatMode === 'completion' && completionPct != null) {
    borderColor = heatmapColor(completionPct) || colors.border;
  }

  return (
    <div
      className="rounded-xl border-2 h-full transition-colors duration-300"
      style={{
        background: colors.bg,
        borderColor,
        minWidth: 400,
      }}
    >
      <div className="px-4 pt-4 pb-2">
        <div className="flex items-center justify-between">
          <span className={`inline-block text-[10px] font-bold uppercase tracking-widest px-2.5 py-1 rounded-full ${colors.badge}`}>
            Phase {section.phase}
          </span>
          {heatMode === 'completion' && completionPct != null && (
            <span className="text-[10px] font-medium text-muted-foreground">
              {completionPct}%
            </span>
          )}
        </div>
        <h3 className="text-base font-bold mt-2 text-foreground">{section.title}</h3>
        {section.description && (
          <p className="text-xs text-muted-foreground mt-1 line-clamp-2">{section.description}</p>
        )}
      </div>
    </div>
  );
}

export const SectionNode = memo(SectionNodeInner);
