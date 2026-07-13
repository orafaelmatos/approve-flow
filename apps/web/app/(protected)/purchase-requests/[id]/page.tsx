"use client";

import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { useState } from "react";
import { toast } from "sonner";

import { PageHeader } from "@/components/page-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Table, TableBody, TableCell, TableHead, TableHeaderCell, TableRow } from "@/components/ui/table";
import { Textarea } from "@/components/ui/textarea";
import { useAuth } from "@/features/auth/auth-context";
import { formatCurrency, formatDate } from "@/lib/utils";
import { approvePurchaseRequest, getPurchaseRequest, purchaseRequestKeys, rejectPurchaseRequest } from "@/services/purchase-requests";

export default function RequestDetailPage() {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();
  const { user } = useAuth();
  const [comment, setComment] = useState("");
  const query = useQuery({
    queryKey: purchaseRequestKeys.detail(id),
    queryFn: () => getPurchaseRequest(id),
  });

  const request = query.data;
  const pendingStep = request?.approval_steps.find((step) => step.status === "pending" && step.approver_id === user?.id);

  const handleDecision = async (action: "approve" | "reject") => {
    if (!request) return;
    try {
      if (action === "approve") {
        await approvePurchaseRequest(request.id, comment || "Approved from detail page.");
      } else {
        await rejectPurchaseRequest(request.id, comment || "Rejected from detail page.");
      }
      toast.success(`Request ${action}d.`);
      await queryClient.invalidateQueries({ queryKey: ["purchase-requests"] });
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      await queryClient.invalidateQueries({ queryKey: purchaseRequestKeys.detail(request.id) });
      setComment("");
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Action failed.");
    }
  };

  if (!request) {
    return <div className="rounded-[1.5rem] border border-white/70 bg-white/85 p-6">Loading request...</div>;
  }

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Request details"
        title={`${request.request_type} • ${request.external_id ?? request.id.slice(0, 8)}`}
        description={`${request.supplier_name} • ${request.department} • ${request.cost_center}`}
        actions={<Badge tone={request.priority === "critical" ? "danger" : "warning"}>{request.priority}</Badge>}
      />
      <div className="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <Card className="space-y-5">
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <p className="text-xs uppercase tracking-[0.25em] text-muted-foreground">Supplier</p>
              <p className="mt-2 font-semibold">{request.supplier_name}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-[0.25em] text-muted-foreground">Value</p>
              <p className="mt-2 font-semibold">{formatCurrency(request.total_amount, request.currency)}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-[0.25em] text-muted-foreground">Requester</p>
              <p className="mt-2 font-semibold">{request.requester.name}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-[0.25em] text-muted-foreground">Status</p>
              <p className="mt-2 font-semibold">{request.status}</p>
            </div>
          </div>
          <Separator />
          <div>
            <p className="text-xs uppercase tracking-[0.25em] text-muted-foreground">Justification</p>
            <p className="mt-2 text-sm text-muted-foreground">{request.justification}</p>
          </div>
          <Separator />
          <div>
            <p className="text-xs uppercase tracking-[0.25em] text-muted-foreground">Items</p>
            <Table className="mt-3">
              <TableHead>
                <tr>
                  <TableHeaderCell>Description</TableHeaderCell>
                  <TableHeaderCell>Material</TableHeaderCell>
                  <TableHeaderCell>Qty</TableHeaderCell>
                  <TableHeaderCell>Line total</TableHeaderCell>
                </tr>
              </TableHead>
              <TableBody>
                {request.items.map((item) => (
                  <TableRow key={item.id}>
                    <TableCell>{item.description}</TableCell>
                    <TableCell>{item.material_code}</TableCell>
                    <TableCell>{item.quantity}</TableCell>
                    <TableCell>{formatCurrency(item.total_price, request.currency)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
          {pendingStep ? (
            <>
              <Separator />
              <div className="space-y-3">
                <p className="text-sm font-semibold">Decision actions</p>
                <Textarea onChange={(event) => setComment(event.target.value)} placeholder="Add your justification or approval note." value={comment} />
                <div className="flex gap-3">
                  <Button onClick={() => void handleDecision("approve")}>Approve</Button>
                  <Button onClick={() => void handleDecision("reject")} variant="danger">
                    Reject
                  </Button>
                </div>
              </div>
            </>
          ) : null}
        </Card>
        <div className="space-y-6">
          <Card>
            <h3 className="text-lg font-semibold">Approval timeline</h3>
            <div className="mt-4 space-y-4">
              {request.approval_steps.map((step) => (
                <div className="rounded-2xl border border-border/80 p-4" key={step.id}>
                  <div className="flex items-center justify-between gap-3">
                    <div>
                      <p className="font-semibold">{step.approver.name}</p>
                      <p className="text-sm text-muted-foreground">Level {step.approval_level} • {step.approver.role}</p>
                    </div>
                    <Badge tone={step.status === "approved" ? "success" : step.status === "rejected" ? "danger" : "warning"}>
                      {step.status}
                    </Badge>
                  </div>
                  <p className="mt-3 text-sm text-muted-foreground">{step.comment || "No comment yet."}</p>
                  <p className="mt-2 text-xs uppercase tracking-[0.2em] text-muted-foreground">{formatDate(step.decided_at)}</p>
                </div>
              ))}
            </div>
          </Card>
          <Card>
            <h3 className="text-lg font-semibold">Audit history</h3>
            <div className="mt-4 space-y-3">
              {request.audit_logs.map((log) => (
                <div className="rounded-2xl bg-slate-50 px-4 py-3" key={log.id}>
                  <p className="font-medium capitalize">{log.action.replaceAll("_", " ")}</p>
                  <p className="mt-1 text-sm text-muted-foreground">{formatDate(log.created_at)}</p>
                </div>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}

