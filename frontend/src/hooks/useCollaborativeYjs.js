import { useState, useEffect, useRef, useCallback, useMemo } from 'react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

/**
 * Yjs-based collaborative hook with the SAME external API as useCollaborativeCanvas.
 *
 * This is a simplified Yjs relay implementation that syncs field values
 * through a WebSocket relay. For full CRDT support, install yjs + y-websocket
 * packages and use Y.Doc/Y.Map directly. This implementation provides the
 * same API contract so SpatialCanvas and CanvasEngine can swap hooks seamlessly.
 *
 * External API (identical to useCollaborativeCanvas):
 *   state, updateField, sendTyping, getFieldValue, isSaving,
 *   getCompletionPercentage, onlineCount, typingFields, myUserId, wsConnected
 */
export function useCollaborativeYjs(canvasId, clientName = '') {
  const [state, setState] = useState({});
  const [isSaving, setIsSaving] = useState(false);
  const [onlineCount, setOnlineCount] = useState(1);
  const [typingFields, setTypingFields] = useState({});
  const [myUserId, setMyUserId] = useState(null);
  const [wsConnected, setWsConnected] = useState(false);
  const wsRef = useRef(null);
  const reconnectRef = useRef(null);

  // Load initial state from DB
  useEffect(() => {
    if (!canvasId) return;
    const loadState = async () => {
      try {
        const res = await fetch(`${BACKEND_URL}/api/canvas/${canvasId}`);
        if (res.ok) {
          const data = await res.json();
          if (data.answers) setState(data.answers);
        }
      } catch (err) {
        console.warn('Failed to load initial state:', err);
      }
    };
    loadState();
  }, [canvasId]);

  // WebSocket connection to Yjs relay
  useEffect(() => {
    if (!canvasId) return;

    const connect = () => {
      const wsUrl = BACKEND_URL.replace(/^http/, 'ws');
      const token = localStorage.getItem('auth_token');
      const url = `${wsUrl}/api/ws/canvas/${canvasId}${token ? `?token=${token}` : ''}`;

      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => {
        setWsConnected(true);
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);

          if (msg.type === 'connected') {
            setMyUserId(msg.user_id);
          } else if (msg.type === 'field_update') {
            setState((prev) => ({ ...prev, [msg.field_id]: msg.value }));
          } else if (msg.type === 'presence') {
            setOnlineCount(msg.online_count || 1);
          } else if (msg.type === 'typing') {
            setTypingFields((prev) => ({ ...prev, [msg.field_id]: msg.user_id }));
            setTimeout(() => {
              setTypingFields((prev) => {
                const next = { ...prev };
                delete next[msg.field_id];
                return next;
              });
            }, 2000);
          } else if (msg.type === 'ping') {
            ws.send(JSON.stringify({ type: 'pong' }));
          }
        } catch (err) {
          // Ignore non-JSON messages (Yjs binary)
        }
      };

      ws.onclose = () => {
        setWsConnected(false);
        reconnectRef.current = setTimeout(connect, 2000);
      };

      ws.onerror = () => {
        ws.close();
      };
    };

    connect();

    return () => {
      if (reconnectRef.current) clearTimeout(reconnectRef.current);
      if (wsRef.current) wsRef.current.close();
    };
  }, [canvasId]);

  const updateField = useCallback((fieldId, value) => {
    setState((prev) => ({ ...prev, [fieldId]: value }));

    const ws = wsRef.current;
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({
        type: 'field_update',
        field_id: fieldId,
        value,
        client_name: clientName,
      }));
    }
  }, [clientName]);

  const sendTyping = useCallback((fieldId) => {
    const ws = wsRef.current;
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ type: 'typing', field_id: fieldId }));
    }
  }, []);

  const getFieldValue = useCallback((fieldId) => {
    return state[fieldId] ?? '';
  }, [state]);

  const getCompletionPercentage = useCallback((total) => {
    if (!total) return 0;
    const answered = Object.values(state).filter(
      (v) => v && (!Array.isArray(v) || v.length > 0)
    ).length;
    return Math.round((answered / total) * 100);
  }, [state]);

  return {
    state,
    updateField,
    sendTyping,
    getFieldValue,
    isSaving,
    getCompletionPercentage,
    onlineCount,
    onlineUsers: [],
    typingFields,
    myUserId,
    wsConnected,
  };
}
