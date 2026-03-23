const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || '';

export const API = `${BACKEND_URL}/api`;
export const EXPORT_URL = `${BACKEND_URL}/api`;

// Derive WebSocket URL: use BACKEND_URL if set, otherwise derive from window.location
export const WS_URL = BACKEND_URL
  ? BACKEND_URL.replace(/^http/, 'ws') + '/api/ws/canvas'
  : (typeof window !== 'undefined'
      ? window.location.origin.replace(/^http/, 'ws') + '/api/ws/canvas'
      : '');

export { BACKEND_URL };
