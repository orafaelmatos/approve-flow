import type { PaginatedResponse, PurchaseRequest } from "@procureflow/shared";

import { apiRequest, buildQuery } from "@/services/api-client";

export type PurchaseRequestFilters = {
  page?: number;
  page_size?: number;
  search?: string;
  status?: string;
  department?: string;
  priority?: string;
  min_amount?: number;
  max_amount?: number;
};

export type PurchaseRequestFormPayload = {
  request_type: string;
  department: string;
  cost_center: string;
  supplier_name: string;
  currency: string;
  priority: string;
  justification: string;
  items: Array<{
    description: string;
    quantity: number;
    unit_price: number;
    material_code: string;
  }>;
  attachments: Array<{ name: string; type: string }>;
};

export const purchaseRequestKeys = {
  list: (filters: PurchaseRequestFilters) => ["purchase-requests", filters] as const,
  detail: (id: string) => ["purchase-requests", id] as const,
};

export const getPurchaseRequests = (filters: PurchaseRequestFilters) =>
  apiRequest<PaginatedResponse<PurchaseRequest>>(`/purchase-requests${buildQuery(filters)}`);

export const getPurchaseRequest = (id: string) => apiRequest<PurchaseRequest>(`/purchase-requests/${id}`);

export const createPurchaseRequest = (payload: PurchaseRequestFormPayload) =>
  apiRequest<PurchaseRequest>("/purchase-requests", {
    method: "POST",
    body: JSON.stringify(payload),
  });

export const updatePurchaseRequest = (id: string, payload: Partial<PurchaseRequestFormPayload>) =>
  apiRequest<PurchaseRequest>(`/purchase-requests/${id}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });

export const deletePurchaseRequest = (id: string) =>
  apiRequest<void>(`/purchase-requests/${id}`, { method: "DELETE" });

export const submitPurchaseRequest = (id: string) =>
  apiRequest<PurchaseRequest>(`/purchase-requests/${id}/submit`, { method: "POST" });

export const cancelPurchaseRequest = (id: string) =>
  apiRequest<PurchaseRequest>(`/purchase-requests/${id}/cancel`, { method: "POST" });

export const approvePurchaseRequest = (id: string, comment: string) =>
  apiRequest<PurchaseRequest>(`/purchase-requests/${id}/approve`, {
    method: "POST",
    body: JSON.stringify({ comment }),
  });

export const rejectPurchaseRequest = (id: string, comment: string) =>
  apiRequest<PurchaseRequest>(`/purchase-requests/${id}/reject`, {
    method: "POST",
    body: JSON.stringify({ comment }),
  });

