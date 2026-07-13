import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { vi } from "vitest";

import { ApprovalQueue } from "@/features/approvals/approval-queue";

describe("ApprovalQueue", () => {
  it("approves an item with a quick action", async () => {
    const onApprove = vi.fn().mockResolvedValue(undefined);
    const onReject = vi.fn().mockResolvedValue(undefined);
    render(
      <ApprovalQueue
        onApprove={onApprove}
        onReject={onReject}
        requests={[
          {
            id: "request-1",
            external_id: "SAP-1",
            request_type: "PR",
            requester_id: "user-1",
            department: "Operations",
            cost_center: "CC-1234",
            supplier_name: "Blue River Logistics",
            currency: "USD",
            total_amount: 2500,
            priority: "high",
            justification: "Freight contract",
            status: "pending_manager",
            current_approval_level: 1,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
            attachments: [],
            requester: { id: "user-1", name: "Ana", email: "ana@test.com", role: "requester", department: "Operations" },
            items: [],
            approval_steps: [
              {
                id: "step-1",
                approver_id: "approver-1",
                approval_level: 1,
                status: "pending",
                comment: null,
                decided_at: null,
                approver: { id: "approver-1", name: "Bruno", email: "bruno@test.com", role: "approver", department: "Operations" },
              },
            ],
            audit_logs: [],
          },
        ]}
      />,
    );

    await userEvent.click(screen.getByRole("button", { name: /approve/i }));

    expect(onApprove).toHaveBeenCalledWith("request-1", "Approved in queue.");
  });
});
