"use client";

import { requestPriorities, requestStatuses } from "@procureflow/shared";

import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";

export type FiltersState = {
  search: string;
  status: string;
  department: string;
  priority: string;
  min_amount: string;
  max_amount: string;
};

export function RequestFilters({
  value,
  onChange,
}: {
  value: FiltersState;
  onChange: (next: FiltersState) => void;
}) {
  return (
    <div className="grid gap-3 rounded-[1.5rem] border border-white/70 bg-white/85 p-4 md:grid-cols-6">
      <Input
        aria-label="Search requests"
        onChange={(event) => onChange({ ...value, search: event.target.value })}
        placeholder="Search supplier or justification"
        value={value.search}
      />
      <Select aria-label="Filter by status" onChange={(event) => onChange({ ...value, status: event.target.value })} value={value.status}>
        <option value="">All statuses</option>
        {requestStatuses.map((status) => (
          <option key={status} value={status}>
            {status}
          </option>
        ))}
      </Select>
      <Input
        aria-label="Filter by department"
        onChange={(event) => onChange({ ...value, department: event.target.value })}
        placeholder="Department"
        value={value.department}
      />
      <Select aria-label="Filter by priority" onChange={(event) => onChange({ ...value, priority: event.target.value })} value={value.priority}>
        <option value="">All priorities</option>
        {requestPriorities.map((priority) => (
          <option key={priority} value={priority}>
            {priority}
          </option>
        ))}
      </Select>
      <Input
        aria-label="Minimum amount"
        onChange={(event) => onChange({ ...value, min_amount: event.target.value })}
        placeholder="Min amount"
        type="number"
        value={value.min_amount}
      />
      <Input
        aria-label="Maximum amount"
        onChange={(event) => onChange({ ...value, max_amount: event.target.value })}
        placeholder="Max amount"
        type="number"
        value={value.max_amount}
      />
    </div>
  );
}

