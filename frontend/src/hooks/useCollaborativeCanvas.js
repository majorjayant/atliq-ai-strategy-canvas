import { useState, useEffect, useCallback, useRef } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;
const WS_URL = BACKEND_URL.replace(/^http/, 'ws') + '/api/ws/canvas';

const DEBOUNCE_MS = 600;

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

  // Track which fields the LOCAL user is actively editing (typing in)
  const activeFieldsRef = useRef(new Set());
  const activeFieldTimersRef = useRef({});

  // Debounce timers for WS field broadcasts
  const broadcastTimersRef = useRef({});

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

    const connect = () => {
      // Pass JWT token as query param if available
      const authToken = localStorage.getItem('auth_token');
      const wsUrl = authToken
        ? `${WS_URL}/${canvasId}?token=${authToken}`
        : `${WS_URL}/${canvasId}`;
      ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        setWsConnected(true);
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);

          // Respond to server heartbeat pings
          if (msg.type === 'ping') {
            if (ws.readyState === WebSocket.OPEN) {
              ws.send(JSON.stringify({ type: 'pong' }));
            }
            return;
          }

          if (msg.type === 'connected') {
            setMyUserId(msg.user_id);
          }

          if (msg.type === 'presence') {
            setOnlineCount(msg.online_count);
            setOnlineUsers(msg.users || []);
          }

          if (msg.type === 'field_update') {
            // FIELD LOCKING: If this user is actively editing this field,
            // IGNORE the remote update to prevent text from disappearing
            if (activeFieldsRef.current.has(msg.field_id)) {
              return;
            }
            setState(prev => ({ ...prev, [msg.field_id]: msg.value }));
          }

          if (msg.type === 'typing') {
            setTypingFields(prev => ({ ...prev, [msg.field_id]: msg.user_id }));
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
        reconnectTimer = setTimeout(connect, 2000);
      };

      ws.onerror = () => {
        ws.close();
      };
    };

    connect();

    return () => {
      clearTimeout(reconnectTimer);
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [canvasId]);

  // Mark a field as "actively being edited" by the local user.
  // While active, remote updates for this field are ignored.
  const markFieldActive = useCallback((fieldId) => {
    activeFieldsRef.current.add(fieldId);
    // Clear any existing timeout for this field
    if (activeFieldTimersRef.current[fieldId]) {
      clearTimeout(activeFieldTimersRef.current[fieldId]);
    }
    // Auto-release lock after 3 seconds of inactivity
    activeFieldTimersRef.current[fieldId] = setTimeout(() => {
      activeFieldsRef.current.delete(fieldId);
    }, 3000);
  }, []);

  // Send a field update — debounced to avoid broadcasting every keystroke
  const updateField = useCallback((fieldId, value) => {
    // Immediately update local state
    const newState = { ...stateRef.current, [fieldId]: value };
    setState(newState);

    // Mark this field as actively being edited
    markFieldActive(fieldId);

    // DEBOUNCE: Clear existing timer for this field, set a new one
    if (broadcastTimersRef.current[fieldId]) {
      clearTimeout(broadcastTimersRef.current[fieldId]);
    }

    broadcastTimersRef.current[fieldId] = setTimeout(() => {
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
              answers: stateRef.current,
            });
          } catch (err) {
            console.error('HTTP save failed:', err);
          } finally {
            setIsSaving(false);
          }
        }, 300);
      }
    }, DEBOUNCE_MS);
  }, [canvasId, clientName, markFieldActive]);

  // Send typing indicator (debounced separately)
  const sendTyping = useCallback((fieldId) => {
    // Mark field as actively edited
    markFieldActive(fieldId);

    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'typing',
        field_id: fieldId,
      }));
    }
  }, [markFieldActive]);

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
