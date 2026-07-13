import type { AuthTokens, AuthUser } from "@procureflow/shared";

import { apiRequest } from "@/services/api-client";

export function loginRequest(email: string, password: string) {
  return apiRequest<AuthTokens>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
    authToken: null,
  });
}

export function refreshRequest(refreshToken: string) {
  return apiRequest<AuthTokens>("/auth/refresh", {
    method: "POST",
    body: JSON.stringify({ refresh_token: refreshToken }),
    authToken: null,
  });
}

export function getCurrentUser(authToken: string) {
  return apiRequest<AuthUser>("/auth/me", {
    authToken,
  });
}

