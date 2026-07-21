const API_BASE = import.meta.env.VITE_API_BASE ?? "";

export function isFirebaseConfigured(): boolean {
  const key = import.meta.env.VITE_FIREBASE_API_KEY;
  return Boolean(key && key !== "demo");
}

export async function loginWithEmailLocal(email: string, password: string) {
  const res = await fetch(`${API_BASE}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    let message = "Login failed";
    try {
      const data = (await res.json()) as { detail?: string };
      message = data.detail ?? message;
    } catch {
      message = (await res.text()) || message;
    }
    throw new Error(message);
  }
  const data = (await res.json()) as { token: string };
  localStorage.setItem("vc_token", data.token);
  return data.token;
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const token = localStorage.getItem("vc_token") ?? "dev-token";
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
      ...options.headers,
    },
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export function getWsUrl(roomId: string, studentId: string): string {
  const base = import.meta.env.VITE_WS_BASE ?? `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.hostname}:8000`;
  return `${base}/ws/${roomId}/${studentId}`;
}
