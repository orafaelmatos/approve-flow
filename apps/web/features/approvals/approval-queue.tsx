"use client";

import { useState } from "react";
import type { ApprovalStep, PurchaseRequest } from "@procureflow/shared";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { formatCurrency, formatDate } from "@/lib/utils";

export function ApprovalQueue({
  requests,
  onApprove,
  onReject,
}: {
  requests: PurchaseRequest[];
  onApprove: (requestId: string, comment: string) => Promise<void>;
  onReject: (requestId: string, comment: string) => Promise<void>;
}) {
  const [comments, setComments] = useState<Record<string, string>>({});

  return (
    <div className="grid gap-4">
      {requests.map((request) => {
        const currentStep = request.approval_steps.find((step) => step.status === "pending") as ApprovalStep | undefined;
        return (
          <Card className="space-y-4" key={request.id}>
            <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="text-xl font-semibold">{request.supplier_name}</h3>
                  <Badge tone={request.priority === "critical" ? "danger" : "warning"}>{request.priority}</Badge>
                </div>
                <p className="mt-2 text-sm text-muted-foreground">
                  {request.justification} • {request.department} • {request.cost_center}
                </p>
              </div>
              <div className="text-right">
                <p className="text-2xl font-semibold">{formatCurrency(request.total_amount, request.currency)}</p>
                <p className="text-sm text-muted-foreground">Updated {formatDate(request.updated_at)}</p>
              </div>
            </div>
            <div className="grid gap-4 md:grid-cols-[1fr_auto_auto]">
              <Input
                onChange={(event) => setComments((current) => ({ ...current, [request.id]: event.target.value }))}
                placeholder={`Comment for level ${currentStep?.approval_level ?? request.current_approval_level}`}
                value={comments[request.id] ?? ""}
              />
              <Button onClick={() => onApprove(request.id, comments[request.id] || "Approved in queue.")}>Approve</Button>
              <Button onClick={() => onReject(request.id, comments[request.id] || "Rejected in queue.")} variant="danger">
                Reject
              </Button>
            </div>
          </Card>
        );
      })}
      {requests.length === 0 ? (
        <Card>
          <p className="text-sm text-muted-foreground">No pending approvals assigned right now.</p>
        </Card>
      ) : null}
    </div>
  );
}

