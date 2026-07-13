import type { IntegrationEvent, IntegrationStatusSummary } from "@procureflow/shared";

import { apiRequest } from "@/services/api-client";

export const integrationKeys = {
  status: ["integrations", "status"] as const,
};

export const getIntegrationStatus = () => apiRequest<IntegrationStatusSummary>("/integrations/sap/status");

export const importFromSAP = () =>
  apiRequest<{ imported: number; request_ids: string[] }>("/integrations/sap/import", { method: "POST" });

export const retryIntegration = (eventId: string) =>
  apiRequest<IntegrationEvent>(`/integrations/sap/${eventId}/retry`, { method: "POST" });

