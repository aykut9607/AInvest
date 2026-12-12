import type { AdminStats, AdminUsersPage } from "../types";
import { authorizedRequest } from "./authorizedRequest";
import { ApiError, messageFrom } from "./http";

// read-only: the admin screen never adds, changes or deletes a user
export async function getAdminStats(): Promise<AdminStats> {
  const { status, body } = await authorizedRequest<AdminStats>("/api/admin/stats");
  if (status !== 200 || !body) throw new ApiError(messageFrom(body, "Could not load the summary."), status);
  return body;
}

export async function getAdminUsers(page: number, size = 20): Promise<AdminUsersPage> {
  const { status, body } = await authorizedRequest<AdminUsersPage>(`/api/admin/users?page=${page}&size=${size}`);
  if (status !== 200 || !body) throw new ApiError(messageFrom(body, "Could not load the users."), status);
  return body;
}
