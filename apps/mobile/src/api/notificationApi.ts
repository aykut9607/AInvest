import type {
  AlertsSummary,
  Inbox,
  NotificationSettings,
  SpendingEntry,
  SpendingInput,
  SpendingRecorded,
} from "../types";
import { authorizedRequest } from "./authorizedRequest";
import { ApiError, messageFrom } from "./http";

// Notification Service through the gateway: /api/notifications/{userId}/** only for the token's own user (403).
// Plain JSON answers (no { data, success } envelope), errors as { message }.

const base = (userId: string) => `/api/notifications/${encodeURIComponent(userId)}`;

// null when there is no Finance profile yet (404): nothing to forecast
export async function getAlerts(userId: string): Promise<AlertsSummary | null> {
  const { status, body } = await authorizedRequest<AlertsSummary>(`${base(userId)}/alerts`);
  if (status === 404) return null;
  if (status !== 200 || !body) throw new ApiError(messageFrom(body, "Could not load the alerts."), status);
  return body;
}

export async function getInbox(userId: string, unreadOnly = false, limit = 50): Promise<Inbox> {
  const { status, body } = await authorizedRequest<Inbox>(
    `${base(userId)}/inbox?unreadOnly=${unreadOnly}&limit=${limit}`
  );
  if (status !== 200 || !body) throw new ApiError(messageFrom(body, "Could not load the notifications."), status);
  return body;
}

export async function markRead(userId: string, id: number): Promise<void> {
  const { status, body } = await authorizedRequest<null>(`${base(userId)}/inbox/${id}/read`, { method: "POST" });
  if (status !== 204) throw new ApiError(messageFrom(body, "Could not update the notification."), status);
}

export async function markAllRead(userId: string): Promise<number> {
  const { status, body } = await authorizedRequest<{ updated: number }>(`${base(userId)}/inbox/read-all`, {
    method: "POST",
  });
  if (status !== 200 || !body) throw new ApiError(messageFrom(body, "Could not update the notifications."), status);
  return body.updated;
}

// this month's spending
export async function listSpending(userId: string): Promise<SpendingEntry[]> {
  const { status, body } = await authorizedRequest<SpendingEntry[]>(`${base(userId)}/spending`);
  if (status !== 200 || !body) throw new ApiError(messageFrom(body, "Could not load the spending."), status);
  return body;
}

export async function recordSpending(userId: string, input: SpendingInput): Promise<SpendingRecorded> {
  const note = input.note?.trim();
  const { status, body } = await authorizedRequest<SpendingRecorded>(`${base(userId)}/spending`, {
    method: "POST",
    body: { amount: input.amount, category: input.category, ...(note ? { note } : {}) },
  });
  if (status !== 201 || !body) throw new ApiError(messageFrom(body, "Could not save the spending."), status);
  return body;
}

export async function deleteSpending(userId: string, id: number): Promise<void> {
  const { status, body } = await authorizedRequest<null>(`${base(userId)}/spending/${id}`, { method: "DELETE" });
  if (status !== 204) throw new ApiError(messageFrom(body, "Could not delete the spending."), status);
}

export async function getSettings(userId: string): Promise<NotificationSettings> {
  const { status, body } = await authorizedRequest<NotificationSettings>(`${base(userId)}/settings`);
  if (status !== 200 || !body) throw new ApiError(messageFrom(body, "Could not load the settings."), status);
  return body;
}

export async function saveSettings(userId: string, settings: NotificationSettings): Promise<NotificationSettings> {
  const { status, body } = await authorizedRequest<NotificationSettings>(`${base(userId)}/settings`, {
    method: "PUT",
    body: settings,
  });
  if (status !== 200 || !body) throw new ApiError(messageFrom(body, "Could not save the settings."), status);
  return body;
}
