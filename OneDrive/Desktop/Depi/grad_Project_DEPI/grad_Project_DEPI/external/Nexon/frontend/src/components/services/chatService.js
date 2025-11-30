import apiClient, { API_BASE_URL } from "./apiClient";

/**
 * Send a user message to the backend /chat endpoint.
 *
 * @param {string} message - The user's message (Arabic or English).
 * @returns {Promise<{reply: string, sql?: string, rows?: any[]}>}
 */
export async function sendChatMessage(message) {
  const response = await apiClient.post("/chat", { message });
  return response.data;
}

// Audio feature removed - no longer generating or playing audio files
// buildAudioUrl function removed as it's no longer needed


