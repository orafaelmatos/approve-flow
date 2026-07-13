import { LoginForm } from "@/features/auth/login-form";

export default function LoginPage() {
  return (
    <main className="flex min-h-screen items-center justify-center px-6 py-12">
      <div className="grid w-full max-w-6xl gap-8 rounded-[2rem] border border-white/70 bg-white/35 p-6 shadow-panel backdrop-blur lg:grid-cols-[1.25fr_0.9fr] lg:p-10">
        <section className="rounded-[1.75rem] bg-slate-950 p-8 text-white">
          <p className="text-xs font-semibold uppercase tracking-[0.35em] text-secondary">Enterprise Flow</p>
          <h1 className="mt-4 text-4xl font-semibold leading-tight">Procurement decisions move faster when the process stays visible.</h1>
          <p className="mt-5 max-w-xl text-sm text-white/70">
            ProcureFlow centralizes PR and PO creation, approval routing, SAP synchronization, and live operational telemetry in one demo-ready portal.
          </p>
          <div className="mt-10 grid gap-4 md:grid-cols-3">
            <article className="rounded-[1.5rem] border border-white/10 bg-white/5 p-4">
              <p className="text-sm font-semibold">Real-time queue</p>
              <p className="mt-2 text-sm text-white/65">Live approval notifications via Server-Sent Events.</p>
            </article>
            <article className="rounded-[1.5rem] border border-white/10 bg-white/5 p-4">
              <p className="text-sm font-semibold">SAP-ready</p>
              <p className="mt-2 text-sm text-white/65">Local and REST connectors with traceable integration events.</p>
            </article>
            <article className="rounded-[1.5rem] border border-white/10 bg-white/5 p-4">
              <p className="text-sm font-semibold">Azure adapters</p>
              <p className="mt-2 text-sm text-white/65">Service Bus, Key Vault, and App Insights abstractions wired for demos.</p>
            </article>
          </div>
        </section>
        <section className="flex items-center justify-center">
          <LoginForm />
        </section>
      </div>
    </main>
  );
}

