import type {
  AlertsSummary,
  Inbox,
  NotificationSettings,
  SpendingEntry,
  SpendingInput,
  SpendingRecorded,
} from "../types/notification";
import { authorizedRequest, currentUserId } from "./authorizedRequest";
import { errorFrom, type CallOptions } from "./http";
import { formatDayInTurkey } from "../lib/format";
import { tx } from "../lib/i18n";
import { alertInEnglish } from "../lib/serviceText";

// Notification Service through the gateway: /api/notifications/{userId}/** only for the token's own user (403).
// Plain JSON answers (no { data, success } envelope), errors as { message }.

const base = () => `/api/notifications/${encodeURIComponent(currentUserId())}`;

// the menu badge listens to this: anything that can change the unread count calls notifyInboxChanged()
const listeners = new Set<() => void>();
export function onInboxChanged(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}
export function notifyInboxChanged() {
  for (const listener of listeners) listener();
}

// null when there is no Finance profile yet (404): nothing to forecast
export async function getAlerts(options: CallOptions = {}): Promise<AlertsSummary | null> {
  const response = await authorizedRequest<AlertsSummary>(`${base()}/alerts`, options);
  if (response.status === 404) return null;
  if (response.status !== 200 || !response.body) throw errorFrom(response, tx("Uyarılar yüklenemedi."));
  // new warnings were written to the inbox by this call
  if (response.body.newCount > 0) notifyInboxChanged();
  const { today, alerts } = response.body;
  return { ...response.body, alerts: alerts.map((alert) => alertInEnglish(alert, today)) };
}

export async function recordSpending(input: SpendingInput, options: CallOptions = {}): Promise<SpendingRecorded> {
  const response = await authorizedRequest<SpendingRecorded>(`${base()}/spending`, {
    ...options,
    method: "POST",
    body: {
      amount: input.amount,
      category: input.category,
      ...(input.note?.trim() ? { note: input.note.trim() } : {}),
      ...(input.spentOn ? { spentOn: input.spentOn } : {}),
    },
  });
  if (response.status !== 201 || !response.body) throw errorFrom(response, tx("Harcama kaydedilemedi."));
  notifyInboxChanged();
  return { ...response.body, newAlerts: response.body.newAlerts.map((alert) => alertInEnglish(alert)) };
}

// this month by default
export async function listSpending(options: CallOptions = {}): Promise<SpendingEntry[]> {
  const response = await authorizedRequest<SpendingEntry[]>(`${base()}/spending`, options);
  if (response.status !== 200 || !response.body) throw errorFrom(response, tx("Harcamalar yüklenemedi."));
  return response.body;
}

export async function deleteSpending(id: number, options: CallOptions = {}): Promise<void> {
  const response = await authorizedRequest<null>(`${base()}/spending/${id}`, { ...options, method: "DELETE" });
  if (response.status !== 204) throw errorFrom(response, tx("Harcama silinemedi."));
}

export async function getInbox(unreadOnly = false, limit = 50, options: CallOptions = {}): Promise<Inbox> {
  const response = await authorizedRequest<Inbox>(`${base()}/inbox?unreadOnly=${unreadOnly}&limit=${limit}`, options);
  if (response.status !== 200 || !response.body) throw errorFrom(response, tx("Bildirimler yüklenemedi."));
  const items = response.body.items.map((item) => alertInEnglish(item, formatDayInTurkey(item.createdAt)));
  return { ...response.body, items };
}

export async function markRead(id: number, options: CallOptions = {}): Promise<void> {
  const response = await authorizedRequest<null>(`${base()}/inbox/${id}/read`, { ...options, method: "POST" });
  if (response.status !== 204) throw errorFrom(response, tx("Bildirim güncellenemedi."));
  notifyInboxChanged();
}

export async function markAllRead(options: CallOptions = {}): Promise<number> {
  const response = await authorizedRequest<{ updated: number }>(`${base()}/inbox/read-all`, { ...options, method: "POST" });
  if (response.status !== 200 || !response.body) throw errorFrom(response, tx("Bildirimler güncellenemedi."));
  notifyInboxChanged();
  return response.body.updated;
}

export async function getSettings(options: CallOptions = {}): Promise<NotificationSettings> {
  const response = await authorizedRequest<NotificationSettings>(`${base()}/settings`, options);
  if (response.status !== 200 || !response.body) throw errorFrom(response, tx("Ayarlar yüklenemedi."));
  return response.body;
}

export async function saveSettings(settings: NotificationSettings, options: CallOptions = {}): Promise<NotificationSettings> {
  const response = await authorizedRequest<NotificationSettings>(`${base()}/settings`, {
    ...options,
    method: "PUT",
    body: settings,
  });
  if (response.status !== 200 || !response.body) throw errorFrom(response, tx("Ayarlar kaydedilemedi."));
  return response.body;
}
