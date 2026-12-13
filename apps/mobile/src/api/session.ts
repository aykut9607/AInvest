import * as SecureStore from "expo-secure-store";
import type { AuthSession } from "../types";

// the tokens of the signed-in user, kept outside React state: the API layer needs them on every call
// and swaps them in place when the access token is refreshed (the screens don't have to re-render for that)
let current: AuthSession | null = null;
let expiredListener: (() => void) | null = null;

// Only the refresh token and the e-mail are kept on the device (expo-secure-store: Android Keystore / iOS Keychain),
// so the app opens signed in. The 15-minute access token is never stored: the next start trades the refresh token
// for a new pair. Identity rotates the refresh token on every refresh, so every setSession writes the new one.
const STORAGE_KEY = "ainvest.session";

interface StoredSession {
  refreshToken: string;
  email: string;
}

// writes run one after another, so a sign-out right after a refresh cannot be overtaken by the older write
let writes: Promise<void> = Promise.resolve();

function persist(session: AuthSession | null): void {
  const value = session ? JSON.stringify({ refreshToken: session.refreshToken, email: session.email } satisfies StoredSession) : null;
  writes = writes
    .then(() =>
      value === null
        ? SecureStore.deleteItemAsync(STORAGE_KEY)
        : SecureStore.setItemAsync(STORAGE_KEY, value, { keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK })
    )
    // a storage failure only means signing in again next time; it must never break the session in memory
    .catch(() => {});
}

export function getSession(): AuthSession | null {
  return current;
}

export function setSession(session: AuthSession | null): void {
  current = session;
  persist(session);
}

// the stored refresh token and e-mail, or null (nothing stored, unreadable, or storage unavailable)
export async function readStoredSession(): Promise<StoredSession | null> {
  try {
    const raw = await SecureStore.getItemAsync(STORAGE_KEY);
    if (!raw) return null;
    const parsed: unknown = JSON.parse(raw);
    if (!parsed || typeof parsed !== "object") return null;
    const { refreshToken, email } = parsed as Record<string, unknown>;
    if (typeof refreshToken !== "string" || refreshToken.length === 0) return null;
    return { refreshToken, email: typeof email === "string" ? email : "" };
  } catch {
    return null;
  }
}

// forgets the stored refresh token without touching the session in memory (a refused token at start-up)
export function clearStoredSession(): void {
  persist(null);
}

// App registers this to go back to the sign-in screen when the refresh token is no longer accepted
export function onSessionExpired(listener: (() => void) | null): void {
  expiredListener = listener;
}

export function expireSession(): void {
  setSession(null);
  expiredListener?.();
}
