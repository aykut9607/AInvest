import type { AdminStats, AdminUsersPage } from "../types/admin";
import { authorizedRequest } from "./authorizedRequest";
import { errorFrom, type CallOptions } from "./http";
import { tx } from "../lib/i18n";

// read-only: the admin page never adds, changes or deletes a user
export async function getAdminStats(options: CallOptions = {}): Promise<AdminStats> {
  const response = await authorizedRequest<AdminStats>("/api/admin/stats", options);
  if (response.status !== 200 || !response.body) throw errorFrom(response, tx("Özet yüklenemedi."));
  return response.body;
}

export async function getAdminUsers(page: number, size = 50, options: CallOptions = {}): Promise<AdminUsersPage> {
  const response = await authorizedRequest<AdminUsersPage>(`/api/admin/users?page=${page}&size=${size}`, options);
  if (response.status !== 200 || !response.body) throw errorFrom(response, tx("Kullanıcılar yüklenemedi."));
  return response.body;
}
