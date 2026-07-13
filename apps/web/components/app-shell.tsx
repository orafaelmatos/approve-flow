"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { BarChart3, ClipboardCheck, ClipboardList, LogOut, Settings2, ShieldCheck, Workflow } from "lucide-react";

import { cn } from "@/lib/utils";
import { useAuth } from "@/features/auth/auth-context";

const navigation = [
  { href: "/dashboard", label: "Dashboard", icon: BarChart3 },
  { href: "/purchase-requests", label: "Requests", icon: ClipboardList },
  { href: "/approvals", label: "Approvals", icon: ClipboardCheck },
  { href: "/integrations", label: "Integrations", icon: Workflow },
  { href: "/admin", label: "Admin", icon: Settings2 },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen p-4 md:p-6">
      <div className="mx-auto grid max-w-7xl gap-6 lg:grid-cols-[280px_minmax(0,1fr)]">
        <aside className="rounded-[2rem] border border-white/70 bg-mesh-glow p-6 shadow-panel">
          <div className="mb-10 space-y-2">
            <p className="text-xs font-semibold uppercase tracking-[0.35em] text-primary">ProcureFlow</p>
            <h1 className="text-3xl font-semibold">Approval cockpit</h1>
            <p className="text-sm text-muted-foreground">Real-time PR and PO operations for enterprise procurement teams.</p>
          </div>
          <div className="mb-8 rounded-[1.5rem] border border-white/70 bg-white/80 p-4">
            <p className="text-xs uppercase tracking-[0.25em] text-muted-foreground">Signed in as</p>
            <div className="mt-3 flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-full bg-primary/15 text-sm font-semibold text-primary">
                {user?.name.slice(0, 2).toUpperCase()}
              </div>
              <div>
                <p className="font-semibold">{user?.name}</p>
                <p className="text-sm text-muted-foreground">{user?.role}</p>
              </div>
            </div>
          </div>
          <nav className="space-y-2">
            {navigation.map((item) => {
              const Icon = item.icon;
              const active = pathname.startsWith(item.href);
              return (
                <Link
                  className={cn(
                    "flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium transition",
                    active ? "bg-primary text-white shadow-lg shadow-primary/20" : "bg-white/60 hover:bg-white/90",
                  )}
                  href={item.href}
                  key={item.href}
                >
                  <Icon className="h-4 w-4" />
                  {item.label}
                </Link>
              );
            })}
          </nav>
          <button
            className="mt-10 flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium text-muted-foreground transition hover:bg-white/70 hover:text-foreground"
            onClick={() => {
              logout();
              router.push("/login");
            }}
            type="button"
          >
            <LogOut className="h-4 w-4" />
            Sign out
          </button>
          <div className="mt-6 rounded-[1.5rem] border border-white/70 bg-slate-950 p-4 text-white">
            <ShieldCheck className="mb-3 h-5 w-5 text-secondary" />
            <p className="text-sm font-semibold">Demo access</p>
            <p className="mt-1 text-sm text-white/70">Use `admin@procureflow.local` with `Demo123!` to explore the full RBAC surface.</p>
          </div>
        </aside>
        <main className="space-y-6">{children}</main>
      </div>
    </div>
  );
}

