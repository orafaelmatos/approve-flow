"use client";

import { startTransition, useDeferredValue, useState } from "react";
import { useQuery } from "@tanstack/react-query";

import { PageHeader } from "@/components/page-header";
import { useAuth } from "@/features/auth/auth-context";
import { type FiltersState, RequestFilters } from "@/features/purchase-requests/request-filters";
import { RequestForm } from "@/features/purchase-requests/request-form";
import { RequestTable } from "@/features/purchase-requests/request-table";
import { getPurchaseRequests, purchaseRequestKeys } from "@/services/purchase-requests";

const defaultFilters: FiltersState = {
  search: "",
  status: "",
  department: "",
  priority: "",
  min_amount: "",
  max_amount: "",
};

export default function PurchaseRequestsPage() {
  const { user } = useAuth();
  const [filters, setFilters] = useState(defaultFilters);
  const [page, setPage] = useState(1);
  const deferredSearch = useDeferredValue(filters.search);

  const query = useQuery({
    queryKey: purchaseRequestKeys.list({
      page,
      page_size: 8,
      search: deferredSearch,
      status: filters.status,
      department: filters.department,
      priority: filters.priority,
      min_amount: filters.min_amount ? Number(filters.min_amount) : undefined,
      max_amount: filters.max_amount ? Number(filters.max_amount) : undefined,
    }),
    queryFn: () =>
      getPurchaseRequests({
        page,
        page_size: 8,
        search: deferredSearch,
        status: filters.status || undefined,
        department: filters.department || undefined,
        priority: filters.priority || undefined,
        min_amount: filters.min_amount ? Number(filters.min_amount) : undefined,
        max_amount: filters.max_amount ? Number(filters.max_amount) : undefined,
      }),
  });

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Purchase requests"
        title="PR and PO workspace"
        description="Filter the live request backlog, inspect approval readiness, and create new drafts or immediate submissions."
      />
      <RequestFilters
        onChange={(next) =>
          startTransition(() => {
            setPage(1);
            setFilters(next);
          })
        }
        value={filters}
      />
      <div className="grid gap-6 xl:grid-cols-[1.25fr_0.75fr]">
        {query.data ? <RequestTable data={query.data} onPageChange={setPage} /> : <div className="rounded-[1.5rem] border border-white/70 bg-white/85 p-6">Loading requests...</div>}
        <RequestForm defaultDepartment={user?.department} />
      </div>
    </div>
  );
}

