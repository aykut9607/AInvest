import { REQUEST_TIMEOUT_MS } from "../config";

// what went wrong, as a code: the screens turn it into text in the user's language (src/i18n)
export type ErrorCode =
  | "unreachable"
  | "serviceDown"
  | "tooManyRequests"
  | "tooManyAttempts"
  | "sessionExpired"
  | "invalidCredentials"
  | "emailTaken"
  | "invalidAuthInput"
  | "loginFailed"
  | "registrationFailed"
  | "explainFailed"
  | "loadProfileFailed"
  | "saveProfileFailed"
  | "calculateFailed"
  | "loadAlertsFailed"
  | "loadNotificationsFailed"
  | "updateNotificationFailed"
  | "updateNotificationsFailed"
  | "loadSpendingFailed"
  | "saveSpendingFailed"
  | "deleteSpendingFailed"
  | "loadSettingsFailed"
  | "saveSettingsFailed"
  | "sendCodeFailed"
  | "invalidCode"
  | "resetPasswordFailed"
  | "verifyEmailFailed"
  | "loadAdminFailed"
  | "loadIqFailed";

// values some codes put into their text
export interface ErrorDetail {
  // "http://localhost:5000" for unreachable
  origin?: string;
  // the platform's network error text (not translated); absent when the call timed out
  reason?: string;
  timedOut?: boolean;
  // gateway path for serviceDown
  path?: string;
  retryAfterSeconds?: number | null;
}

export class ApiError extends Error {
  // serverMessage: the service's own { message } text, shown as sent; without it the screen translates the code
  constructor(
    public code: ErrorCode,
    public status?: number,
    public serverMessage: string | null = null,
    public detail: ErrorDetail = {}
  ) {
    super(serverMessage ?? code);
  }
}

// small fetch wrapper: JSON in/out, timeout, and readable error messages for every service
export interface RequestOptions {
  method?: string;
  body?: unknown;
  // e.g. the Authorization header for calls that need a token
  headers?: Record<string, string>;
  // overrides REQUEST_TIMEOUT_MS (the AI calls need much longer)
  timeoutMs?: number;
}

export interface ApiResponse<T> {
  status: number;
  body: T | null;
  // seconds from the Retry-After header (the gateway sends it with 429), null when absent
  retryAfterSeconds: number | null;
}

export async function request<T>(url: string, options: RequestOptions = {}): Promise<ApiResponse<T>> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), options.timeoutMs ?? REQUEST_TIMEOUT_MS);

  let response: Response;
  try {
    response = await fetch(url, {
      method: options.method ?? "GET",
      headers: { "Content-Type": "application/json", ...options.headers },
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
      signal: controller.signal,
    });
  } catch (err) {
    // network error or timeout - the service is most likely not running
    // regex instead of new URL(): React Native's URL does not implement every property
    const origin = url.match(/^https?:\/\/[^/]+/)?.[0] ?? url;
    const timedOut = controller.signal.aborted;
    const reason = timedOut ? undefined : err instanceof Error ? err.message : String(err);
    throw new ApiError("unreachable", undefined, null, { origin, reason, timedOut });
  } finally {
    clearTimeout(timer);
  }

  const text = await response.text();
  let body: unknown = null;
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = null;
    }
  }

  // an empty 502/503/504 comes from the gateway itself: the service behind it is down or not answering
  // (a service's own 502, e.g. Finance when IQ fails, has a body with a message and is passed on as usual)
  if (body === null && [502, 503, 504].includes(response.status)) {
    const path = url.replace(/^https?:\/\/[^/]+/, "");
    throw new ApiError("serviceDown", response.status, null, { path });
  }

  const retryAfter = Number(response.headers.get("Retry-After"));
  return {
    status: response.status,
    body: body as T | null,
    retryAfterSeconds: Number.isFinite(retryAfter) && retryAfter > 0 ? retryAfter : null,
  };
}

// both the .NET Result envelope and the Identity ErrorResponse carry a "message" field: it is shown as sent;
// without one the error carries the code only
export function errorFrom(body: unknown, code: ErrorCode, status?: number): ApiError {
  if (body && typeof body === "object" && "message" in body) {
    const message = (body as { message?: unknown }).message;
    if (typeof message === "string" && message.length > 0) return new ApiError(code, status, message);
  }
  return new ApiError(code, status);
}
