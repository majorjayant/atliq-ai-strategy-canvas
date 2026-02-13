import { useState, useEffect, useCallback } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const useCanvasState = (canvasId) => {
  const [state, setState] = useState({});
  const [isSaving, setIsSaving] = useState(false);
  const [lastSaved, setLastSaved] = useState(null);
  const [saveTimeout, setSaveTimeout] = useState(null);

  // Load initial state
  useEffect(() => {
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

  // Auto-save with debounce
  const saveState = useCallback(async (newState) => {
    setIsSaving(true);
    try {
      await axios.post(`${API}/canvas/save`, {
        canvas_id: canvasId,
        client_name: 'Inditech × AtliQ AI Strategy Canvas',
        answers: newState
      });
      setLastSaved(new Date());
    } catch (error) {
      console.error('Failed to save canvas state:', error);
    } finally {
      setIsSaving(false);
    }
  }, [canvasId]);

  const updateField = useCallback((fieldId, value) => {
    const newState = { ...state, [fieldId]: value };
    setState(newState);

    // Clear existing timeout
    if (saveTimeout) {
      clearTimeout(saveTimeout);
    }

    // Set new timeout for auto-save (800ms debounce)
    const timeout = setTimeout(() => {
      saveState(newState);
    }, 800);
    setSaveTimeout(timeout);
  }, [state, saveState, saveTimeout]);

  const getFieldValue = useCallback((fieldId) => {
    return state[fieldId] || '';
  }, [state]);

  const getCompletionPercentage = useCallback((totalQuestions) => {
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
    getFieldValue,
    isSaving,
    lastSaved,
    getCompletionPercentage
  };
};