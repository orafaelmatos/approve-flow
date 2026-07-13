"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/features/auth/auth-context";

const loginSchema = z.object({
  email: z.string().email("Use a valid email."),
  password: z.string().min(6, "Password must have at least 6 characters."),
});

type LoginValues = z.infer<typeof loginSchema>;

export function LoginForm() {
  const router = useRouter();
  const { login } = useAuth();
  const form = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "admin@procureflow.local",
      password: "Demo123!",
    },
  });

  const onSubmit = form.handleSubmit(async (values) => {
    form.clearErrors("root");
    try {
      await login(values.email, values.password);
      router.push("/dashboard");
    } catch (error) {
      form.setError("root", { message: error instanceof Error ? error.message : "Login failed." });
    }
  });

  return (
    <Card className="w-full max-w-md border-white/60 bg-white/92 p-8">
      <CardHeader className="px-0">
        <p className="text-xs font-semibold uppercase tracking-[0.35em] text-primary">ProcureFlow</p>
        <CardTitle className="text-3xl">Corporate approvals without the spreadsheet drift</CardTitle>
        <CardDescription>
          Sign in with the demo account or any seeded user to explore PR and PO workflows.
        </CardDescription>
      </CardHeader>
      <form className="space-y-5" onSubmit={onSubmit}>
        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input id="email" type="email" {...form.register("email")} />
          {form.formState.errors.email ? <p className="text-sm text-danger">{form.formState.errors.email.message}</p> : null}
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">Password</Label>
          <Input id="password" type="password" {...form.register("password")} />
          {form.formState.errors.password ? <p className="text-sm text-danger">{form.formState.errors.password.message}</p> : null}
        </div>
        {form.formState.errors.root ? <p className="text-sm text-danger">{form.formState.errors.root.message}</p> : null}
        <Button className="w-full" disabled={form.formState.isSubmitting} type="submit">
          {form.formState.isSubmitting ? "Signing in..." : "Enter portal"}
        </Button>
      </form>
    </Card>
  );
}

