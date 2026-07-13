"use client";

import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";

import { AppShell } from "@/components/app-shell";
import { useAuth } from "@/features/auth/auth-context";
import { useRealtimeBridge } from "@/hooks/use-realtime-bridge";

export default function ProtectedLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { isLoading, user } = useAuth();

  useRealtimeBridge();

  useEffect(() => {
    if (!isLoading && !user && pathname !== "/login") {
      router.replace("/login");
    }
  }, [isLoading, pathname, router, user]);

  if (isLoading || !user) {
    return (
      <main className="flex min-h-screen items-center justify-center">
        <div className="rounded-full border border-border bg-white/90 px-5 py-3 text-sm text-muted-foreground shadow-panel">
          Loading workspace...
        </div>
      </main>
    );
  }

  return <AppShell>{children}</AppShell>;
}
