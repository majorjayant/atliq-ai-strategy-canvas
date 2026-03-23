const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

if (!BACKEND_URL) {
  console.error('REACT_APP_BACKEND_URL is not set. API calls will fail.');
}

export const API = `${BACKEND_URL}/api`;
export const EXPORT_URL = `${BACKEND_URL}/api`;
export const WS_URL = BACKEND_URL ? BACKEND_URL.replace(/^http/, 'ws') + '/api/ws/canvas' : '';
export { BACKEND_URL };
