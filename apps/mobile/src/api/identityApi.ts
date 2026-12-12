import { GATEWAY_URL } from "../config";
import type { AuthSession } from "../types";
import { ApiError, messageFrom, request, tooManyRequestsMessage } from "./http";

interface AuthResponse {
  accessToken: string;
  refreshToken: string;
  emailVerified?: boolean;
}

export function login(email: string, password: string): Promise<AuthSession> {
  return authenticate("/auth/login", { email, password }, "Login failed.");
}

export function register(email: string, password: string): Promise<AuthSession> {
  return authenticate("/auth/register", { email, password }, "Registration failed.");
}

// trades the refresh token for a new pair; Identity rotates it, so the old refresh token stops working
export function refresh(refreshToken: string): Promise<AuthSession> {
  return authenticate("/auth/refresh", { refreshToken }, "Your session has expired. Please sign in again.");
}

// the /auth routes need no token at the gateway; POST /auth/login is limited to 5 attempts per minute per IP
async function authenticate(path: string, payload: object, fallback: string): Promise<AuthSession> {
  const { status, body, retryAfterSeconds } = await request<AuthResponse>(`${GATEWAY_URL}${path}`, {
    method: "POST",
    body: payload,
  });

  if (status === 429) {
    throw new ApiError(tooManyRequestsMessage("Too many attempts.", retryAfterSeconds), status);
  }
  if (status !== 200 || !body?.accessToken) {
    throw new ApiError(messageFrom(body, fallback), status);
  }

  const claims = decodeJwtPayload(body.accessToken);
  return {
    accessToken: body.accessToken,
    refreshToken: body.refreshToken,
    userId: String(claims.sub),
    // refreshed tokens carry no e-mail (Identity stores only its hash); authorizedRequest keeps the old one
    email: String(claims.email ?? ""),
    role: typeof claims.role === "string" ? claims.role : undefined,
    emailVerified: body.emailVerified,
  };
}

// --- forgot password and e-mail verification: 6-digit codes Identity mails (no token needed) ---

// 202 for every address, so the app cannot tell whether an account exists
export function forgotPassword(email: string): Promise<void> {
  return postCode("/auth/forgot-password", { email }, "Could not send the code.");
}

export function resetPassword(email: string, code: string, newPassword: string): Promise<void> {
  return postCode("/auth/reset-password", { email, code, newPassword }, "Could not change the password.");
}

export function verifyEmail(email: string, code: string): Promise<void> {
  return postCode("/auth/verify-email", { email, code }, "Could not verify the e-mail address.");
}

export function resendVerification(email: string): Promise<void> {
  return postCode("/auth/verify-email/resend", { email }, "Could not send the code.");
}

async function postCode(path: string, payload: object, fallback: string): Promise<void> {
  const { status, body, retryAfterSeconds } = await request<{ message: string }>(`${GATEWAY_URL}${path}`, {
    method: "POST",
    body: payload,
  });
  if (status === 429) {
    throw new ApiError(tooManyRequestsMessage("Too many attempts.", retryAfterSeconds), status);
  }
  if (status !== 200 && status !== 202) {
    throw new ApiError(messageFrom(body, fallback), status);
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
