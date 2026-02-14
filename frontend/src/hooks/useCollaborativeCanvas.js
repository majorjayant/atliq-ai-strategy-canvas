import { useState, useEffect, useCallback, useRef } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;
const WS_URL = BACKEND_URL.replace(/^http/, 'ws') + '/api/ws/canvas';

export const useCollaborativeCanvas = (canvasId, clientName = '') => {
  const [state, setState] = useState({});
  const [isSaving, setIsSaving] = useState(false);
  const [onlineUsers, setOnlineUsers] = useState([]);
  const [onlineCount, setOnlineCount] = useState(0);
  const [typingFields, setTypingFields] = useState({});
  const [myUserId, setMyUserId] = useState(null);
  const [wsConnected, setWsConnected] = useState(false);

  const wsRef = useRef(null);
  const stateRef = useRef(state);
  const saveTimeoutRef = useRef(null);
  const typingTimeoutsRef = useRef({});

  // Keep ref in sync
  useEffect(() => {
    stateRef.current = state;
  }, [state]);

  // Load initial state from DB
  useEffect(() => {
    if (!canvasId) return;
    const loadState = async () => {
      try {
        const response = await axios.get(`${API}/canvas/${canvasId}`);
        if (response.data.answers) {
          setState(response.data.answers);
        }
      } catch (error) {
        console.error('Failed to load canvas state:', error);
      }
    };
    loadState();
  }, [canvasId]);

  // WebSocket connection
  useEffect(() => {
    if (!canvasId) return;

    let ws;
    let reconnectTimer;
    let pingInterval;

    const connect = () => {
      ws = new WebSocket(`${WS_URL}/${canvasId}`);
      wsRef.current = ws;

      ws.onopen = () => {
        setWsConnected(true);
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);

          if (msg.type === 'connected') {
            setMyUserId(msg.user_id);
          }

          if (msg.type === 'presence') {
            setOnlineCount(msg.online_count);
            setOnlineUsers(msg.users || []);
          }

          if (msg.type === 'field_update') {
            // Another user changed a field — merge into local state
            setState(prev => ({ ...prev, [msg.field_id]: msg.value }));
          }

          if (msg.type === 'typing') {
            // Show typing indicator for this field
            setTypingFields(prev => ({ ...prev, [msg.field_id]: msg.user_id }));
            // Clear after 2s
            if (typingTimeoutsRef.current[msg.field_id]) {
              clearTimeout(typingTimeoutsRef.current[msg.field_id]);
            }
            typingTimeoutsRef.current[msg.field_id] = setTimeout(() => {
              setTypingFields(prev => {
                const next = { ...prev };
                delete next[msg.field_id];
                return next;
              });
            }, 2000);
          }
        } catch (e) {
          console.error('WS message parse error:', e);
        }
      };

      ws.onclose = () => {
        setWsConnected(false);
        // Auto-reconnect after 2s
        reconnectTimer = setTimeout(connect, 2000);
      };

      ws.onerror = () => {
        ws.close();
      };
    };

    connect();

    return () => {
      clearTimeout(reconnectTimer);
      clearInterval(pingInterval);
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [canvasId]);

  // Send a field update via WebSocket
  const updateField = useCallback((fieldId, value) => {
    const newState = { ...stateRef.current, [fieldId]: value };
    setState(newState);

    // Broadcast via WebSocket
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'field_update',
        field_id: fieldId,
        value: value,
        client_name: clientName,
      }));
    } else {
      // Fallback: HTTP save if WS is down
      if (saveTimeoutRef.current) clearTimeout(saveTimeoutRef.current);
      saveTimeoutRef.current = setTimeout(async () => {
        setIsSaving(true);
        try {
          await axios.post(`${API}/canvas/save`, {
            canvas_id: canvasId,
            client_name: clientName,
            answers: newState
          });
        } catch (err) {
          console.error('HTTP save failed:', err);
        } finally {
          setIsSaving(false);
        }
      }, 800);
    }
  }, [canvasId, clientName]);

  // Send typing indicator
  const sendTyping = useCallback((fieldId) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'typing',
        field_id: fieldId,
      }));
    }
  }, []);

  const getFieldValue = useCallback((fieldId) => {
    return state[fieldId] || '';
  }, [state]);

  const getCompletionPercentage = useCallback((totalQuestions) => {
    if (totalQuestions === 0) return 0;
    const answered = Object.values(state).filter(v => {
      if (Array.isArray(v)) return v.length > 0;
      if (typeof v === 'string') return v.trim().length > 0;
      return v !== null && v !== undefined;
    }).length;
    return Math.round((answered / totalQuestions) * 100);
  }, [state]);

  return {
    state,
    updateField,
    sendTyping,
    getFieldValue,
    isSaving,
    getCompletionPercentage,
    onlineCount,
    onlineUsers,
    typingFields,
    myUserId,
    wsConnected,
  };
};
