/**
 * API Service for Backend Communication
 * 
 * This service handles all API calls to the FastAPI backend.
 * It includes error handling and timeout management.
 */

import { API_ENDPOINTS, REQUEST_TIMEOUT, getAPIErrorMessage } from '../config/api.config';

// ============================================================================
// TYPE DEFINITIONS
// ============================================================================

export interface PredictionResponse {
  success: boolean;
  predicted_class: string;
  confidence: number;
  top_3_predictions: Array<{
    class: string;
    confidence: number;
  }>;
  error?: string;
}

export interface CropRecommendationRequest {
  N: number;
  P: number;
  K: number;
  temperature: number;
  humidity: number;
  ph: number;
  rainfall: number;
}

export interface CropRecommendationResponse {
  success: boolean;
  recommended_crop: string;
  confidence: number;
  top_3_recommendations: Array<{
    crop: string;
    confidence: number;
  }>;
  error?: string;
}

export interface HealthCheckResponse {
  status: string;
  model_loaded: boolean;
  num_classes: number;
  crop_model_loaded?: boolean;
}

export interface TranscriptionResponse {
  success: boolean;
  transcription: string;
  language: string;
  error?: string;
}

export interface TTSResponse {
  success: boolean;
  audio_base64: string;
  format: string;
  language: string;
  error?: string;
}

// ============================================================================
// API SERVICE CLASS
// ============================================================================

class APIService {
  /**
   * Check if the backend is healthy and reachable
   */
  async checkHealth(): Promise<HealthCheckResponse> {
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

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error: any) {
      console.error('Health check failed:', error);
      throw new Error(getAPIErrorMessage(error));
    }
  }

  /**
   * Predict plant disease from an image
   */
  async predictDisease(imageUri: string): Promise<PredictionResponse> {
    try {
      const formData = new FormData();
      
      // Extract filename from URI
      const filename = imageUri.split('/').pop() || 'plant_image.jpg';
      
      // Create file object for upload
      const file = {
        uri: imageUri,
        type: 'image/jpeg',
        name: filename,
      } as any;

      formData.append('file', file);

      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT);

      const response = await fetch(API_ENDPOINTS.predict, {
        method: 'POST',
        body: formData,
        headers: {
          'Content-Type': 'multipart/form-data',
          'ngrok-skip-browser-warning': 'true',
        },
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
      }

      const result: PredictionResponse = await response.json();
      return result;
    } catch (error: any) {
      console.error('Disease prediction failed:', error);
      throw new Error(getAPIErrorMessage(error));
    }
  }

  /**
   * Get crop recommendation based on soil and climate data
   */
  async recommendCrop(data: CropRecommendationRequest): Promise<CropRecommendationResponse> {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT);

      const response = await fetch(API_ENDPOINTS.recommendCrop, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'ngrok-skip-browser-warning': 'true',
        },
        body: JSON.stringify(data),
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
      }

      const result: CropRecommendationResponse = await response.json();
      return result;
    } catch (error: any) {
      console.error('Crop recommendation failed:', error);
      throw new Error(getAPIErrorMessage(error));
    }
  }

  /**
   * Transcribe audio to text
   */
  async transcribeAudio(audioUri: string): Promise<TranscriptionResponse> {
    try {
      const formData = new FormData();
      
      const filename = audioUri.split('/').pop() || 'audio.mp3';
      
      const file = {
        uri: audioUri,
        type: 'audio/mpeg',
        name: filename,
      } as any;

      formData.append('file', file);

      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT);

      const response = await fetch(API_ENDPOINTS.sttTranscribe, {
        method: 'POST',
        body: formData,
        headers: {
          'Content-Type': 'multipart/form-data',
          'ngrok-skip-browser-warning': 'true',
        },
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
      }

      const result: TranscriptionResponse = await response.json();
      return result;
    } catch (error: any) {
      console.error('Audio transcription failed:', error);
      throw new Error(getAPIErrorMessage(error));
    }
  }

  /**
   * Convert text to speech
   */
  async textToSpeech(text: string, language: string = 'en'): Promise<TTSResponse> {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT);

      const response = await fetch(API_ENDPOINTS.ttsSpeak, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'ngrok-skip-browser-warning': 'true',
        },
        body: JSON.stringify({ text, language }),
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
      }

      const result: TTSResponse = await response.json();
      return result;
    } catch (error: any) {
      console.error('Text-to-speech failed:', error);
      throw new Error(getAPIErrorMessage(error));
    }
  }

  /**
   * Get all available disease classes
   */
  async getClasses(): Promise<{ num_classes: number; classes: string[] }> {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 5000);

      const response = await fetch(API_ENDPOINTS.classes, {
        method: 'GET',
        headers: {
          'ngrok-skip-browser-warning': 'true',
        },
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error: any) {
      console.error('Get classes failed:', error);
      throw new Error(getAPIErrorMessage(error));
    }
  }
}

// Export singleton instance
export const apiService = new APIService();

// Export individual functions for convenience
export const {
  checkHealth,
  predictDisease,
  recommendCrop,
  transcribeAudio,
  textToSpeech,
  getClasses,
} = apiService;
