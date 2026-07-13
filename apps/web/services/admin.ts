import type { AdminUser, ApprovalRule } from "@procureflow/shared";

import { apiRequest } from "@/services/api-client";

export const adminKeys = {
  users: ["admin", "users"] as const,
  rules: ["admin", "rules"] as const,
};

export const getAdminUsers = () => apiRequest<AdminUser[]>("/admin/users");
export const getApprovalRules = () => apiRequest<ApprovalRule[]>("/admin/approval-rules");

export const createAdminUser = (payload: {
  name: string;
  email: string;
  role: string;
  department: string;
  password: string;
}) =>
  apiRequest<AdminUser>("/admin/users", {
    method: "POST",
    body: JSON.stringify(payload),
  });

export const updateAdminUser = (id: string, payload: Partial<AdminUser> & { password?: string }) =>
  apiRequest<AdminUser>(`/admin/users/${id}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });

export const updateApprovalRules = (payload: Array<{ id: string; config?: Record<string, unknown>; description?: string; is_active?: boolean }>) =>
  apiRequest<ApprovalRule[]>("/admin/approval-rules", {
    method: "PATCH",
    body: JSON.stringify(payload),
  });

