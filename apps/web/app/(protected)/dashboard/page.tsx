"use client";

import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { PageHeader } from "@/components/page-header";
import { StatCard } from "@/components/stat-card";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { dashboardKeys, getApprovalMetrics, getDashboardSummary, getRecentActivity, getSpendByDepartment } from "@/services/dashboard";
import { formatCurrency, formatDate } from "@/lib/utils";

const palette = ["#0ea5e9", "#f59e0b", "#10b981", "#ef4444"];

export default function DashboardPage() {
  const summaryQuery = useQuery({ queryKey: dashboardKeys.summary, queryFn: getDashboardSummary });
  const metricsQuery = useQuery({ queryKey: dashboardKeys.approvalMetrics, queryFn: getApprovalMetrics });
  const spendQuery = useQuery({ queryKey: dashboardKeys.spendByDepartment, queryFn: getSpendByDepartment });
  const activityQuery = useQuery({ queryKey: dashboardKeys.recentActivity, queryFn: getRecentActivity });

  const summary = summaryQuery.data;

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Operational view"
        title="Live procurement signal"
        description="Track pending demand, financial exposure, approval throughput, and the latest workflow activity across PR and PO operations."
      />

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {summary ? (
          <>
            <StatCard hint="Awaiting manager or finance action" label="Pending requests" value={String(summary.pending_requests)} />
            <StatCard hint="Open value still in workflow" label="Pending spend" value={formatCurrency(summary.pending_amount)} />
            <StatCard hint="Completed with SAP confirmation" label="Approved" value={String(summary.approved_requests)} />
            <StatCard hint="Integration failures surfaced" label="Integration failures" value={String(summary.integration_failures)} />
          </>
        ) : (
          Array.from({ length: 4 }).map((_, index) => <Skeleton className="h-36" key={index} />)
        )}
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <Card>
          <CardHeader>
            <CardTitle>Approval outcomes</CardTitle>
            <CardDescription>Completed versus rejected decisions for the current demo dataset.</CardDescription>
          </CardHeader>
          <div className="h-80">
            <ResponsiveContainer>
              <BarChart data={metricsQuery.data ?? []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#dbe5ea" />
                <XAxis dataKey="label" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="approved" fill="#10b981" radius={[10, 10, 0, 0]} />
                <Bar dataKey="rejected" fill="#ef4444" radius={[10, 10, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Spend by department</CardTitle>
            <CardDescription>Approved and completed purchase amounts grouped by operating area.</CardDescription>
          </CardHeader>
          <div className="h-80">
            <ResponsiveContainer>
              <PieChart>
                <Pie data={spendQuery.data ?? []} dataKey="amount" innerRadius={70} outerRadius={110} nameKey="department">
                  {(spendQuery.data ?? []).map((entry, index) => (
                    <Cell fill={palette[index % palette.length]} key={entry.department} />
                  ))}
                </Pie>
                <Tooltip formatter={(value: number) => formatCurrency(value)} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </section>

      <section className="grid gap-6 xl:grid-cols-[1fr_0.95fr]">
        <Card>
          <CardHeader>
            <CardTitle>Department totals</CardTitle>
            <CardDescription>Approved spend concentration across business units.</CardDescription>
          </CardHeader>
          <div className="space-y-4">
            {(spendQuery.data ?? []).map((item) => (
              <div className="flex items-center justify-between rounded-2xl bg-slate-50 px-4 py-3" key={item.department}>
                <div>
                  <p className="font-medium">{item.department}</p>
                  <p className="text-sm text-muted-foreground">Approved expenditure</p>
                </div>
                <p className="font-semibold">{formatCurrency(item.amount)}</p>
              </div>
            ))}
          </div>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Recent activity</CardTitle>
            <CardDescription>Audit log highlights from the latest approval decisions and request updates.</CardDescription>
          </CardHeader>
          <div className="space-y-4">
            {(activityQuery.data ?? []).map((item) => (
              <div className="rounded-2xl border border-border/80 p-4" key={item.id}>
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium capitalize">{item.action.replaceAll("_", " ")}</p>
                  <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground">{formatDate(item.created_at)}</p>
                </div>
                <p className="mt-2 text-sm text-muted-foreground">
                  {item.actor_name} updated {item.entity_type} #{item.entity_id.slice(0, 8)}
                </p>
              </div>
            ))}
          </div>
        </Card>
      </section>
    </div>
  );
}

