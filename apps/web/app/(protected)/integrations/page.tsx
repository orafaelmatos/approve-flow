"use client";

import { useQuery, useQueryClient } from "@tanstack/react-query";
import { RotateCcw, Send } from "lucide-react";
import { toast } from "sonner";

import { PageHeader } from "@/components/page-header";
import { StatCard } from "@/components/stat-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeaderCell, TableRow } from "@/components/ui/table";
import { formatDate } from "@/lib/utils";
import { getIntegrationStatus, importFromSAP, integrationKeys, retryIntegration } from "@/services/integrations";

export default function IntegrationsPage() {
  const queryClient = useQueryClient();
  const query = useQuery({ queryKey: integrationKeys.status, queryFn: getIntegrationStatus });

  const sync = async () => {
    try {
      const result = await importFromSAP();
      toast.success(`${result.imported} purchase requests imported from SAP mock.`);
      await queryClient.invalidateQueries({ queryKey: ["purchase-requests"] });
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      await queryClient.invalidateQueries({ queryKey: integrationKeys.status });
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Import failed.");
    }
  };

  const retry = async (eventId: string) => {
    try {
      await retryIntegration(eventId);
      toast.success("Integration retried.");
      await queryClient.invalidateQueries({ queryKey: integrationKeys.status });
      await queryClient.invalidateQueries({ queryKey: ["purchase-requests"] });
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Retry failed.");
    }
  };

  const data = query.data;

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="SAP integrations"
        title="Enterprise connectivity"
        description="Monitor simulated SAP imports and outbound approval confirmations with retry support and auditability."
        actions={
          <Button onClick={() => void sync()}>
            <Send className="mr-2 h-4 w-4" />
            Import from SAP
          </Button>
        }
      />
      {data ? (
        <>
          <section className="grid gap-4 md:grid-cols-4">
            <StatCard hint="Events recorded by the adapter layer" label="Total events" value={String(data.total)} />
            <StatCard hint="Awaiting or in-flight processing" label="Pending" value={String(data.pending)} />
            <StatCard hint="Finished with SAP acknowledgement" label="Processed" value={String(data.processed)} />
            <StatCard hint="Need manual review or retry" label="Failed" value={String(data.failed)} />
          </section>
          <Card className="overflow-hidden p-0">
            <Table>
              <TableHead>
                <tr>
                  <TableHeaderCell>Source</TableHeaderCell>
                  <TableHeaderCell>Event</TableHeaderCell>
                  <TableHeaderCell>Status</TableHeaderCell>
                  <TableHeaderCell>Retries</TableHeaderCell>
                  <TableHeaderCell>Created</TableHeaderCell>
                  <TableHeaderCell>Payload</TableHeaderCell>
                  <TableHeaderCell />
                </tr>
              </TableHead>
              <TableBody>
                {data.events.map((event) => (
                  <TableRow key={event.id}>
                    <TableCell>{event.source}</TableCell>
                    <TableCell>{event.event_type}</TableCell>
                    <TableCell>
                      <Badge tone={event.status === "processed" ? "success" : event.status === "failed" ? "danger" : "warning"}>{event.status}</Badge>
                    </TableCell>
                    <TableCell>{event.retry_count}</TableCell>
                    <TableCell>{formatDate(event.created_at)}</TableCell>
                    <TableCell>
                      <pre className="max-w-xs whitespace-pre-wrap text-xs text-muted-foreground">
                        {JSON.stringify(event.payload, null, 2)}
                      </pre>
                    </TableCell>
                    <TableCell>
                      {event.status === "failed" ? (
                        <Button onClick={() => void retry(event.id)} size="sm" variant="outline">
                          <RotateCcw className="mr-2 h-4 w-4" />
                          Retry
                        </Button>
                      ) : null}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </Card>
        </>
      ) : (
        <div className="rounded-[1.5rem] border border-white/70 bg-white/85 p-6">Loading integrations...</div>
      )}
    </div>
  );
}

