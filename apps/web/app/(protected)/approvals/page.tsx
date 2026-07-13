"use client";

import { useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { PageHeader } from "@/components/page-header";
import { Card } from "@/components/ui/card";
import { ApprovalQueue } from "@/features/approvals/approval-queue";
import { formatDate } from "@/lib/utils";
import { approvalKeys, approveFromQueue, getApprovalHistory, getPendingApprovals, rejectFromQueue } from "@/services/approvals";

export default function ApprovalsPage() {
  const queryClient = useQueryClient();
  const pendingQuery = useQuery({ queryKey: approvalKeys.pending, queryFn: getPendingApprovals });
  const historyQuery = useQuery({ queryKey: approvalKeys.history, queryFn: getApprovalHistory });

  const mutate = async (type: "approve" | "reject", requestId: string, comment: string) => {
    try {
      if (type === "approve") {
        await approveFromQueue(requestId, comment);
      } else {
        await rejectFromQueue(requestId, comment);
      }
      toast.success(`Request ${type}d.`);
      await queryClient.invalidateQueries({ queryKey: ["approvals"] });
      await queryClient.invalidateQueries({ queryKey: ["purchase-requests"] });
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Unable to complete the action.");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Approval queue"
        title="Actionable procurement work"
        description="Prioritize critical spend, compare context, and complete decisions without leaving the queue."
      />
      <ApprovalQueue
        onApprove={(requestId, comment) => mutate("approve", requestId, comment)}
        onReject={(requestId, comment) => mutate("reject", requestId, comment)}
        requests={pendingQuery.data ?? []}
      />
      <Card>
        <h3 className="text-lg font-semibold">Approval history</h3>
        <div className="mt-4 space-y-3">
          {(historyQuery.data ?? []).map((step) => (
            <div className="rounded-2xl border border-border/80 p-4" key={step.id}>
              <div className="flex items-center justify-between">
                <p className="font-medium">{step.approver.name} • level {step.approval_level}</p>
                <p className="text-sm text-muted-foreground">{formatDate(step.decided_at)}</p>
              </div>
              <p className="mt-2 text-sm text-muted-foreground">{step.comment || "No comment provided."}</p>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}

