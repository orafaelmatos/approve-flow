import { render, screen } from "@testing-library/react";
import { vi } from "vitest";

import { RequestTable } from "@/features/purchase-requests/request-table";

describe("RequestTable", () => {
  it("renders request rows and pagination controls", () => {
    render(
      <RequestTable
        data={{
          items: [
            {
              id: "1",
              external_id: "SAP-001",
              request_type: "PR",
              requester_id: "u1",
              department: "Operations",
              cost_center: "CC-1001",
              supplier_name: "Atlas Packaging",
              currency: "USD",
              total_amount: 1200,
              priority: "critical",
              justification: "Boxes",
              status: "pending_manager",
              current_approval_level: 1,
              created_at: new Date().toISOString(),
              updated_at: new Date().toISOString(),
              attachments: [],
              requester: { id: "u1", name: "Ana", email: "ana@test.com", role: "requester", department: "Operations" },
              items: [],
              approval_steps: [],
              audit_logs: [],
            },
          ],
          meta: { page: 1, page_size: 10, total: 1 },
        }}
        onPageChange={vi.fn()}
      />,
    );

    expect(screen.getByText("Atlas Packaging")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /next/i })).toBeDisabled();
  });
});

