
export const API_BASE_URL = "http://127.0.0.1:8000";

export interface ResearchTask {
  id: number;
  user_id: number;
  question: string;
  mode: string;
  status: string;
  progress: number;
  result_markdown: string | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface UploadedDocument {
  id: number;
  original_filename: string;
  file_type: string;
  file_size: number;
  created_at: string;
}

export interface DocumentDetail extends UploadedDocument {
  extracted_text: string;
}

export function getToken(): string | null {
  return localStorage.getItem("research_access_token");
}

export function saveToken(token: string): void {
  localStorage.setItem("research_access_token", token);
}

export function clearToken(): void {
  localStorage.removeItem("research_access_token");
}

export async function apiRequest<T = any>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), 15000);

  const headers = new Headers(options.headers);

  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const token = getToken();

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
      signal: controller.signal,
    });

    const responseText = await response.text();

    let data: any = null;

    try {
      data = responseText ? JSON.parse(responseText) : null;
    } catch {
      data = null;
    }

    if (!response.ok) {
      throw new Error(
        data?.detail ||
        data?.message ||
        `Server error: ${response.status}`
      );
    }

    return data as T;
  } catch (error) {
    if (controller.signal.aborted) {
      throw new Error(
        "The server did not respond within 15 seconds. Check that the backend and PostgreSQL are running."
      );
    }

    if (error instanceof TypeError) {
      throw new Error(
        "Cannot connect to the backend at http://127.0.0.1:8000. Check the backend server."
      );
    }

    throw error;
  } finally {
    window.clearTimeout(timeoutId);
  }
}
