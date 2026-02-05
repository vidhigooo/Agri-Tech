/**
 * API Configuration for Backend Connection
 * 
 * For development with ngrok:
 * 1. Start your backend: cd backend && python run_server.py
 * 2. In a new terminal, run: ngrok http 8000
 * 3. Copy the HTTPS URL from ngrok (e.g., https://abc123.ngrok.io)
 * 4. Update API_BASE_URL below with your ngrok URL
 * 5. Rebuild your app if using production build
 */

// ============================================================================
// CONFIGURATION
// ============================================================================

/**
 * Base URL for the FastAPI backend
 * 
 * DEVELOPMENT OPTIONS:
 * - Local (Web only): 'http://localhost:8000'
 * - Local Network (Phone): 'http://YOUR_IP:8000' (e.g., 'http://192.168.1.100:8000')
 * - ngrok (Recommended): 'https://YOUR_NGROK_ID.ngrok.io' (e.g., 'https://abc123.ngrok.io')
 * 
 * PRODUCTION:
 * - Your deployed backend URL: 'https://api.yourdomain.com'
 */
export const API_BASE_URL = 'https://unliftable-cheryll-snider.ngrok-free.dev';

/**
 * API Endpoints
 */
export const API_ENDPOINTS = {
  // Health check
  health: `${API_BASE_URL}/health`,
  
  // Plant disease classification
  predict: `${API_BASE_URL}/predict`,
  
  // Get all disease classes
  classes: `${API_BASE_URL}/classes`,
  
  // Crop recommendation
  recommendCrop: `${API_BASE_URL}/recommend-crop`,
  
  // Speech to text
  sttTranscribe: `${API_BASE_URL}/stt/transcribe`,
  
  // Text to speech
  ttsSpeak: `${API_BASE_URL}/tts/speak`,
};

/**
 * Request timeout in milliseconds
 */
export const REQUEST_TIMEOUT = 30000; // 30 seconds

/**
 * Helper function to check if API is reachable
 */
export const checkAPIHealth = async (): Promise<boolean> => {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 5000);
    
    const response = await fetch(API_ENDPOINTS.health, {
      method: 'GET',
      headers: {
        'ngrok-skip-browser-warning': 'true',
      },
      signal: controller.signal,
    });
    
    clearTimeout(timeoutId);
    return response.ok;
  } catch (error) {
    console.error('API health check failed:', error);
    return false;
  }
};

/**
 * Helper function to get user-friendly error messages
 */
export const getAPIErrorMessage = (error: any): string => {
  if (error.message === 'Network request failed') {
    return 'Cannot connect to server. Please check:\n1. Backend server is running\n2. ngrok URL is correct in config\n3. Internet connection is active';
  }
  
  if (error.name === 'AbortError' || error.message.includes('timeout')) {
    return 'Request timed out. Please check your internet connection.';
  }
  
  return error.message || 'An unexpected error occurred';
};
