import React from 'react';

const CURSOR_COLORS = [
  '#ef4444', '#3b82f6', '#10b981', '#f59e0b',
  '#8b5cf6', '#ec4899', '#06b6d4', '#f97316',
];

function getCursorColor(userId) {
  if (!userId) return CURSOR_COLORS[0];
  let hash = 0;
  for (let i = 0; i < userId.length; i++) {
    hash = userId.charCodeAt(i) + ((hash << 5) - hash);
  }
  return CURSOR_COLORS[Math.abs(hash) % CURSOR_COLORS.length];
}

/**
 * Renders remote user cursors on the spatial canvas.
 * Currently shows typing indicators per field; full cursor tracking
 * requires Yjs awareness protocol (Phase 4 enhancement).
 */
export const CursorOverlay = ({ typingFields, myUserId }) => {
  const remoteTyping = Object.entries(typingFields).filter(
    ([, userId]) => userId !== myUserId
  );

  if (remoteTyping.length === 0) return null;

  return (
    <div className="absolute top-14 right-4 z-20 space-y-1">
      {remoteTyping.map(([fieldId, userId]) => {
        const color = getCursorColor(userId);
        return (
          <div
            key={`${fieldId}-${userId}`}
            className="flex items-center gap-2 px-2.5 py-1 rounded-full text-[11px] font-medium shadow-sm border"
            style={{
              backgroundColor: `${color}15`,
              borderColor: `${color}40`,
              color,
            }}
          >
            <span
              className="w-2 h-2 rounded-full animate-pulse"
              style={{ backgroundColor: color }}
            />
            <span>{userId.slice(0, 12)}</span>
            <span className="opacity-60">typing in {fieldId}</span>
          </div>
        );
      })}
    </div>
  );
};
