"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { PageHeader } from "@/components/page-header";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { SwitchBoard } from "@/components/ui/switch-board";
import { Textarea } from "@/components/ui/textarea";
import { adminKeys, createAdminUser, getAdminUsers, getApprovalRules, updateApprovalRules } from "@/services/admin";

const userSchema = z.object({
  name: z.string().min(2),
  email: z.string().email(),
  role: z.enum(["requester", "approver", "finance", "admin"]),
  department: z.string().min(2),
  password: z.string().min(6),
});

type UserValues = z.infer<typeof userSchema>;

export default function AdminPage() {
  const queryClient = useQueryClient();
  const usersQuery = useQuery({ queryKey: adminKeys.users, queryFn: getAdminUsers });
  const rulesQuery = useQuery({ queryKey: adminKeys.rules, queryFn: getApprovalRules });
  const form = useForm<UserValues>({
    resolver: zodResolver(userSchema),
    defaultValues: {
      name: "",
      email: "",
      role: "requester",
      department: "Operations",
      password: "Demo123!",
    },
  });

  const saveUser = form.handleSubmit(async (values) => {
    try {
      await createAdminUser(values);
      toast.success("User created.");
      form.reset();
      await queryClient.invalidateQueries({ queryKey: adminKeys.users });
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Unable to create user.");
    }
  });

  const toggleRule = async (ruleId: string, isActive: boolean, config: Record<string, unknown>, description: string) => {
    try {
      await updateApprovalRules([{ id: ruleId, is_active: isActive, config, description }]);
      toast.success("Rule updated.");
      await queryClient.invalidateQueries({ queryKey: adminKeys.rules });
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Unable to update rule.");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Administration"
        title="Access and policy controls"
        description="Manage users, tweak approval thresholds, and demonstrate the RBAC and configuration surfaces."
      />
      <div className="grid gap-6 xl:grid-cols-[0.85fr_1.15fr]">
        <Card>
          <h3 className="text-lg font-semibold">Create user</h3>
          <form className="mt-4 space-y-4" onSubmit={saveUser}>
            <div className="space-y-2">
              <Label htmlFor="name">Name</Label>
              <Input id="name" {...form.register("name")} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="email">Email</Label>
              <Input id="email" {...form.register("email")} />
            </div>
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="role">Role</Label>
                <Select id="role" {...form.register("role")}>
                  <option value="requester">requester</option>
                  <option value="approver">approver</option>
                  <option value="finance">finance</option>
                  <option value="admin">admin</option>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="department">Department</Label>
                <Input id="department" {...form.register("department")} />
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">Password</Label>
              <Input id="password" {...form.register("password")} />
            </div>
            <Button type="submit">Create user</Button>
          </form>
        </Card>
        <Card>
          <h3 className="text-lg font-semibold">Users</h3>
          <div className="mt-4 space-y-3">
            {(usersQuery.data ?? []).map((user) => (
              <div className="flex items-center justify-between rounded-2xl border border-border/80 p-4" key={user.id}>
                <div>
                  <p className="font-medium">{user.name}</p>
                  <p className="text-sm text-muted-foreground">
                    {user.email} • {user.role} • {user.department}
                  </p>
                </div>
                <SwitchBoard checked={user.is_active} label={user.is_active ? "Active" : "Inactive"} />
              </div>
            ))}
          </div>
        </Card>
      </div>
      <Card>
        <h3 className="text-lg font-semibold">Approval rules</h3>
        <div className="mt-4 grid gap-4 xl:grid-cols-2">
          {(rulesQuery.data ?? []).map((rule) => (
            <div className="rounded-[1.5rem] border border-border/80 p-4" key={rule.id}>
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="font-semibold">{rule.name}</p>
                  <p className="mt-1 text-sm text-muted-foreground">{rule.description}</p>
                </div>
                <Button
                  onClick={() => void toggleRule(rule.id, !rule.is_active, rule.config, rule.description)}
                  size="sm"
                  variant={rule.is_active ? "secondary" : "outline"}
                >
                  {rule.is_active ? "Enabled" : "Disabled"}
                </Button>
              </div>
              <Textarea className="mt-4 font-mono text-xs" readOnly value={JSON.stringify(rule.config, null, 2)} />
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}

