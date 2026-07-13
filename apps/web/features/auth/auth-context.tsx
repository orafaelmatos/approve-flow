"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";

import type { AuthUser } from "@procureflow/shared";

import { getCurrentUser, loginRequest, refreshRequest } from "@/services/auth";

type AuthState = {
  user: AuthUser | null;
  accessToken: string | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
};

const AuthContext = createContext<AuthState | null>(null);

const ACCESS_TOKEN_KEY = "procureflow.access_token";
const REFRESH_TOKEN_KEY = "procureflow.refresh_token";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const bootstrap = async () => {
      const storedAccessToken = window.localStorage.getItem(ACCESS_TOKEN_KEY);
      const storedRefreshToken = window.localStorage.getItem(REFRESH_TOKEN_KEY);
      if (!storedAccessToken) {
        setIsLoading(false);
        return;
      }
      setAccessToken(storedAccessToken);
      try {
        const currentUser = await getCurrentUser(storedAccessToken);
        setUser(currentUser);
      } catch {
        if (storedRefreshToken) {
          try {
            const tokens = await refreshRequest(storedRefreshToken);
            window.localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access_token);
            window.localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
            setAccessToken(tokens.access_token);
            const currentUser = await getCurrentUser(tokens.access_token);
            setUser(currentUser);
          } catch {
            window.localStorage.removeItem(ACCESS_TOKEN_KEY);
            window.localStorage.removeItem(REFRESH_TOKEN_KEY);
          }
        }
      } finally {
        setIsLoading(false);
      }
    };
    void bootstrap();
  }, []);

  const login = async (email: string, password: string) => {
    const tokens = await loginRequest(email, password);
    window.localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access_token);
    window.localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
    setAccessToken(tokens.access_token);
    const currentUser = await getCurrentUser(tokens.access_token);
    setUser(currentUser);
  };

  const logout = () => {
    window.localStorage.removeItem(ACCESS_TOKEN_KEY);
    window.localStorage.removeItem(REFRESH_TOKEN_KEY);
    setAccessToken(null);
    setUser(null);
  };

  const value = useMemo(
    () => ({ user, accessToken, isLoading, login, logout }),
    [accessToken, isLoading, user],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider.");
  }
  return context;
}

export function getStoredAccessToken() {
  if (typeof window === "undefined") {
    return null;
  }
  return window.localStorage.getItem(ACCESS_TOKEN_KEY);
}

