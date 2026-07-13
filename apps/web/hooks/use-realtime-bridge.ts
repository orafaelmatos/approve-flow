"use client";

import { useEffect } from "react";
import { useQueryClient } from "@tanstack/react-query";

import { useAuth } from "@/features/auth/auth-context";
import { API_BASE_URL } from "@/services/api-client";

const realtimeEvents = [
  "purchase_request.created",
  "approval.requested",
  "purchase_request.approved",
  "purchase_request.rejected",
  "integration.completed",
  "integration.failed",
] as const;

export function useRealtimeBridge() {
  const queryClient = useQueryClient();
  const { accessToken } = useAuth();

  useEffect(() => {
    if (!accessToken) {
      return;
    }
    const onEvent = (_eventName: string, payload: Record<string, unknown>) => {
      void queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      void queryClient.invalidateQueries({ queryKey: ["purchase-requests"] });
      void queryClient.invalidateQueries({ queryKey: ["approvals"] });
      void queryClient.invalidateQueries({ queryKey: ["integrations"] });
      const requestId = typeof payload.request_id === "string" ? payload.request_id : null;
      if (requestId) {
        void queryClient.invalidateQueries({ queryKey: ["purchase-requests", requestId] });
      }
    };
    const source = new EventSource(`${API_BASE_URL}/stream/events?access_token=${accessToken}`);
    realtimeEvents.forEach((eventName) => {
      source.addEventListener(eventName, (event) => {
        const payload = JSON.parse((event as MessageEvent<string>).data) as Record<string, unknown>;
        onEvent(eventName, payload);
      });
    });
    return () => source.close();
  }, [accessToken, queryClient]);
}
