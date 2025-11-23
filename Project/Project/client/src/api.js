const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api").replace(/\/$/, "");
const AUTH_TOKEN_KEY = "mamicare_auth_token";

export function getAuthToken() {
  return localStorage.getItem(AUTH_TOKEN_KEY);
}

export function setAuthToken(token) {
  if (token) {
    localStorage.setItem(AUTH_TOKEN_KEY, token);
  } else {
    localStorage.removeItem(AUTH_TOKEN_KEY);
  }
}

function buildHeaders(extraHeaders = {}) {
  const token = getAuthToken();
  const authHeader = token ? { Authorization: `Bearer ${token}` } : {};
  return {
    "Content-Type": "application/json",
    ...authHeader,
    ...extraHeaders,
  };
}

function buildUrl(path) {
  if (path.startsWith("/")) {
    path = path.slice(1);
  }
  return `${API_BASE_URL}/${path}`;
}

async function request(path, options = {}) {
  const response = await fetch(buildUrl(path), {
    headers: buildHeaders(options.headers),
    ...options,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed with status ${response.status}`);
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

export async function initSession(existingUserId, language) {
  const payload = {};
  if (existingUserId) {
    payload.user_id = existingUserId;
  }
  if (language) {
    payload.language = language;
  }

  return request("session/init", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateSession(userId, data) {
  return request(`session/${userId}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function sendChatMessage(message, userId, language, sessionId = null) {
  const payload = { message, user_id: userId, language };
  if (sessionId) {
    payload.session_id = sessionId;
  }
  return request("chat/ask", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function sendChatMessageV2(message, userId, language, sessionId = null) {
  const payload = { message, user_id: userId, language };
  if (sessionId) {
    payload.session_id = sessionId;
  }
  // Route all chat traffic to the new classifier-based endpoint
  // This ensures safety_classifier, context_memory, RAG, and crisis templates are used
  return request("chat/ask", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

/**
 * New context-aware chat endpoint with LLM integration.
 * Uses rule-based classifier + LLM for empathetic responses.
 */
export async function sendChatContextMessage(text, sessionId, userId = null) {
  const payload = { 
    text,
    session_id: sessionId || `session_${Date.now()}`,
  };
  if (userId) {
    payload.user_id = userId;
  }
  return request("chat/ask", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function fetchChatSessions(userId) {
  return request(`chat/sessions?user_id=${encodeURIComponent(userId)}`);
}

export async function fetchChatSession(sessionId, userId) {
  return request(`chat/sessions/${sessionId}?user_id=${encodeURIComponent(userId)}`);
}

export async function deleteConversation(sessionId, userId) {
  return request(`chat/sessions/${sessionId}?user_id=${encodeURIComponent(userId)}`, {
    method: "DELETE",
  });
}

export async function createNewSession(userId, language = "en") {
  return request(`chat/sessions/new?user_id=${encodeURIComponent(userId)}&language=${encodeURIComponent(language)}`, {
    method: "POST",
  });
}

export async function getLatestEpds(sessionId) {
  return request(`screening/epds/latest/${encodeURIComponent(sessionId)}`, {
    method: "GET",
  });
}

export async function startEpds(language) {
  const lang = language || "en";
  return request(`screening/epds/start?language=${encodeURIComponent(lang)}`);
}

export async function submitEpds(responses, userId, sessionId, language = "en") {
  return request("screening/epds/submit", {
    method: "POST",
    body: JSON.stringify({ 
      responses, 
      user_id: userId,
      session_id: sessionId,
      language 
    }),
  });
}

export async function fetchMetrics() {
  return request("metrics");
}

/* === Authentication === */

export async function registerUser(payload) {
  return request("auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function loginUser(payload) {
  return request("auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function setupTwoFactor() {
  return request("auth/2fa/setup", {
    method: "POST",
  });
}

export async function enableTwoFactor(payload) {
  return request("auth/2fa/enable", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function verifyTwoFactor(payload) {
  return request("auth/2fa/verify", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
