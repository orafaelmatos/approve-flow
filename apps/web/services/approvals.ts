import type { ApprovalStep, PurchaseRequest } from "@procureflow/shared";

import { apiRequest } from "@/services/api-client";

export const approvalKeys = {
  pending: ["approvals", "pending"] as const,
  history: ["approvals", "history"] as const,
};

export const getPendingApprovals = () => apiRequest<PurchaseRequest[]>("/approvals/pending");
export const getApprovalHistory = () => apiRequest<ApprovalStep[]>("/approvals/history");

export const approveFromQueue = (id: string, comment: string) =>
  apiRequest<PurchaseRequest>(`/approvals/${id}/approve`, {
    method: "POST",
    body: JSON.stringify({ comment }),
  });

export const rejectFromQueue = (id: string, comment: string) =>
  apiRequest<PurchaseRequest>(`/approvals/${id}/reject`, {
    method: "POST",
    body: JSON.stringify({ comment }),
  });

