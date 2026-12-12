import { GATEWAY_URL } from "../config";
import type { AuthSession } from "../types";
import { ApiError, errorFrom, request, type ErrorCode } from "./http";

interface AuthResponse {
  accessToken: string;
  refreshToken: string;
  emailVerified?: boolean;
}

export function login(email: string, password: string): Promise<AuthSession> {
  return authenticate("/auth/login", { email, password }, "loginFailed");
}

export function register(email: string, password: string): Promise<AuthSession> {
  return authenticate("/auth/register", { email, password }, "registrationFailed");
}

// trades the refresh token for a new pair; Identity rotates it, so the old refresh token stops working
export function refresh(refreshToken: string): Promise<AuthSession> {
  return authenticate("/auth/refresh", { refreshToken }, "sessionExpired");
}

// the /auth routes need no token at the gateway; POST /auth/login is limited to 5 attempts per minute per IP
async function authenticate(path: string, payload: object, fallback: ErrorCode): Promise<AuthSession> {
  const { status, body, retryAfterSeconds } = await request<AuthResponse>(`${GATEWAY_URL}${path}`, {
    method: "POST",
    body: payload,
  });

  if (status === 429) {
    throw new ApiError("tooManyAttempts", status, null, { retryAfterSeconds });
  }
  // Identity's own texts are English; the known cases get a code so the screen shows them in the user's language
  if (path !== "/auth/refresh") {
    if (status === 401) throw new ApiError("invalidCredentials", status);
    if (status === 409) throw new ApiError("emailTaken", status);
    if (status === 400) throw new ApiError("invalidAuthInput", status);
  }
  if (status !== 200 || !body?.accessToken) {
    throw errorFrom(body, fallback, status);
  }

  const claims = decodeJwtPayload(body.accessToken);
  return {
    accessToken: body.accessToken,
    refreshToken: body.refreshToken,
    userId: String(claims.sub),
    // refreshed tokens carry no e-mail (Identity stores only its hash); authorizedRequest keeps the old one
    // on sign-in the typed address is the fallback, so the verification screen always knows where the code went
    email: String(claims.email ?? (payload as { email?: string }).email ?? ""),
    role: typeof claims.role === "string" ? claims.role : undefined,
    emailVerified: body.emailVerified,
  };
}

// --- forgot password and e-mail verification: 6-digit codes Identity mails (no token needed) ---

// 202 for every address, so the app cannot tell whether an account exists
export function forgotPassword(email: string): Promise<void> {
  return postCode("/auth/forgot-password", { email }, "sendCodeFailed");
}

export function resetPassword(email: string, code: string, newPassword: string): Promise<void> {
  return postCode("/auth/reset-password", { email, code, newPassword }, "resetPasswordFailed");
}

export function verifyEmail(email: string, code: string): Promise<void> {
  return postCode("/auth/verify-email", { email, code }, "verifyEmailFailed");
}

export function resendVerification(email: string): Promise<void> {
  return postCode("/auth/verify-email/resend", { email }, "sendCodeFailed");
}

async function postCode(path: string, payload: object, fallback: ErrorCode): Promise<void> {
  const { status, body, retryAfterSeconds } = await request<{ message: string }>(`${GATEWAY_URL}${path}`, {
    method: "POST",
    body: payload,
  });
  if (status === 429) {
    throw new ApiError("tooManyAttempts", status, null, { retryAfterSeconds });
  }
  // Identity's code errors are English; the expired / wrong code case gets a code so it is shown in the user's language
  if (status === 400 && body?.message === "The code is invalid or has expired") {
    throw new ApiError("invalidCode", status);
  }
  if (status !== 200 && status !== 202) {
    throw errorFrom(body, fallback, status);
  }
}

// reads the claims without verifying the signature - the gateway verifies it on every call
function decodeJwtPayload(token: string): Record<string, unknown> {
  const payload = token.split(".")[1] ?? "";
  // JWT uses base64url: swap the url-safe characters back and restore the padding
  const base64 = payload.replace(/-/g, "+").replace(/_/g, "/");
  const padded = base64 + "=".repeat((4 - (base64.length % 4)) % 4);
  return JSON.parse(atob(padded));
}
