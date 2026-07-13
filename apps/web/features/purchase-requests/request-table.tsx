import Link from "next/link";
import { priorityLabels, statusLabels, type PaginatedResponse, type PurchaseRequest } from "@procureflow/shared";

import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeaderCell, TableRow } from "@/components/ui/table";
import { cn } from "@/lib/utils";
import { formatCurrency, formatDate } from "@/lib/utils";

function statusTone(status: PurchaseRequest["status"]) {
  if (status === "completed" || status === "approved") return "success";
  if (status === "rejected" || status === "integration_failed") return "danger";
  if (status === "pending_manager" || status === "pending_finance") return "warning";
  return "info";
}

export function RequestTable({
  data,
  onPageChange,
}: {
  data: PaginatedResponse<PurchaseRequest>;
  onPageChange: (page: number) => void;
}) {
  return (
    <Card className="overflow-hidden p-0">
      <Table>
        <TableHead>
          <tr>
            <TableHeaderCell>ID</TableHeaderCell>
            <TableHeaderCell>Requester</TableHeaderCell>
            <TableHeaderCell>Supplier</TableHeaderCell>
            <TableHeaderCell>Status</TableHeaderCell>
            <TableHeaderCell>Priority</TableHeaderCell>
            <TableHeaderCell>Amount</TableHeaderCell>
            <TableHeaderCell>Updated</TableHeaderCell>
            <TableHeaderCell />
          </tr>
        </TableHead>
        <TableBody>
          {data.items.map((request) => (
            <TableRow key={request.id}>
              <TableCell>
                <div className="font-semibold">{request.external_id ?? request.id.slice(0, 8)}</div>
                <div className="text-xs text-muted-foreground">{request.request_type}</div>
              </TableCell>
              <TableCell>
                <div>{request.requester.name}</div>
                <div className="text-xs text-muted-foreground">{request.department}</div>
              </TableCell>
              <TableCell>{request.supplier_name}</TableCell>
              <TableCell>
                <Badge tone={statusTone(request.status)}>{statusLabels[request.status]}</Badge>
              </TableCell>
              <TableCell>
                <Badge tone={request.priority === "critical" ? "danger" : "neutral"}>{priorityLabels[request.priority]}</Badge>
              </TableCell>
              <TableCell>{formatCurrency(request.total_amount, request.currency)}</TableCell>
              <TableCell>{formatDate(request.updated_at)}</TableCell>
              <TableCell className="text-right">
                <Link className={cn(buttonVariants({ size: "sm", variant: "outline" }))} href={`/purchase-requests/${request.id}`}>
                  View
                </Link>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
      <div className="flex items-center justify-between border-t border-border/80 px-4 py-4">
        <p className="text-sm text-muted-foreground">
          Showing {data.items.length} of {data.meta.total} requests
        </p>
        <div className="flex gap-2">
          <Button
            disabled={data.meta.page <= 1}
            onClick={() => onPageChange(data.meta.page - 1)}
            size="sm"
            variant="outline"
          >
            Previous
          </Button>
          <Button
            disabled={data.meta.page * data.meta.page_size >= data.meta.total}
            onClick={() => onPageChange(data.meta.page + 1)}
            size="sm"
            variant="outline"
          >
            Next
          </Button>
        </div>
      </div>
    </Card>
  );
}
