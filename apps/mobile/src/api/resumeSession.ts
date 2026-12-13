import type { AuthSession } from "../types";
import { ApiError } from "./http";
import { refresh } from "./identityApi";
import { clearStoredSession, readStoredSession, setSession } from "./session";

// At start-up: trades the stored refresh token for a new pair and signs the user in without the sign-in screen.
// A refused token (expired after 7 days, revoked by "forgot password", or already rotated) is forgotten; when the
// backend cannot be reached it is kept, so the next start with a connection still works. null = show sign-in.
export async function resumeSession(): Promise<AuthSession | null> {
  const stored = await readStoredSession();
  if (!stored) return null;
  try {
    const renewed = await refresh(stored.refreshToken);
    // refreshed tokens carry no e-mail (Identity stores only its hash), so the stored one is kept
    const session = { ...renewed, email: renewed.email || stored.email };
    setSession(session);
    return session;
  } catch (err) {
    const status = err instanceof ApiError ? err.status : undefined;
    const refused = status !== undefined && status >= 400 && status < 500 && status !== 429;
    if (refused) clearStoredSession();
    return null;
  }
}
