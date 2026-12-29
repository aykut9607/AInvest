import { GATEWAY_URL } from "../config";
import type { AuthSession } from "../types/api";
import { ApiError, SessionExpiredError, errorFrom, request, throwIfRateLimited } from "./http";
import { sessionFromTokens } from "./session";
import { tx } from "../lib/i18n";

interface AuthResponse {
  accessToken: string;
  refreshToken: string;
  emailVerified?: boolean;
}

// The /auth routes need no token at the gateway. POST /auth/login is limited to 5 attempts a minute per IP
// (429 + Retry-After). Identity: 400 validation, 401 wrong credentials, 409 e-mail already registered.

export function login(email: string, password: string): Promise<AuthSession> {
  return authenticate("/auth/login", { email, password }, tx("Giriş yapılamadı."), email);
}

export function register(email: string, password: string): Promise<AuthSession> {
  return authenticate("/auth/register", { email, password }, tx("Kayıt oluşturulamadı."), email);
}

// --- şifremi unuttum and e-mail verification (6-digit codes Identity mails; nothing here needs a token) ---

// 202 for every address, so the page cannot tell whether an account exists
export async function forgotPassword(email: string): Promise<void> {
  await postCode("/auth/forgot-password", { email }, tx("Kod gönderilemedi."));
}

export async function resetPassword(email: string, code: string, newPassword: string): Promise<void> {
  await postCode("/auth/reset-password", { email, code, newPassword }, tx("Şifre değiştirilemedi."));
}

export async function verifyEmail(email: string, code: string): Promise<void> {
  await postCode("/auth/verify-email", { email, code }, tx("E-posta doğrulanamadı."));
}

export async function resendVerification(email: string): Promise<void> {
  await postCode("/auth/verify-email/resend", { email }, tx("Kod gönderilemedi."));
}

async function postCode(path: string, payload: object, fallback: string): Promise<void> {
  const response = await request<{ message: string }>(`${GATEWAY_URL}${path}`, { method: "POST", body: payload });
  throwIfRateLimited(response, (seconds) => tx("Çok fazla deneme. {0} saniye sonra tekrar deneyin.", seconds));
  if (response.status !== 200 && response.status !== 202) throw errorFrom(response, fallback);
}

// trades the refresh token for a new pair; Identity rotates it, so the old refresh token stops working
export async function refresh(refreshToken: string, email = ""): Promise<AuthSession> {
  try {
    return await authenticate("/auth/refresh", { refreshToken }, tx("Oturum yenilenemedi."), email);
  } catch (err) {
    if (err instanceof ApiError && err.status === 401) throw new SessionExpiredError();
    throw err;
  }
}

async function authenticate(path: string, payload: object, fallback: string, email: string): Promise<AuthSession> {
  const response = await request<AuthResponse>(`${GATEWAY_URL}${path}`, { method: "POST", body: payload });
  throwIfRateLimited(response, (seconds) => tx("Çok fazla deneme. {0} saniye sonra tekrar deneyin.", seconds));

  const { status, body } = response;
  if ((status !== 200 && status !== 201) || !body?.accessToken || !body.refreshToken) {
    throw errorFrom(response, fallback);
  }
  try {
    const session = sessionFromTokens(body.accessToken, body.refreshToken, email);
    return typeof body.emailVerified === "boolean" ? { ...session, emailVerified: body.emailVerified } : session;
  } catch {
    throw new ApiError(tx("Kimlik servisinden gelen oturum bilgisi okunamadı."), status);
  }
}
