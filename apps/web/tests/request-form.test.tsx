import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { vi } from "vitest";

import { RequestForm } from "@/features/purchase-requests/request-form";

const { createPurchaseRequest, submitPurchaseRequest } = vi.hoisted(() => ({
  createPurchaseRequest: vi.fn(),
  submitPurchaseRequest: vi.fn(),
}));

vi.mock("@/services/purchase-requests", () => ({
  createPurchaseRequest,
  submitPurchaseRequest,
  purchaseRequestKeys: { list: () => ["purchase-requests"] },
}));

describe("RequestForm", () => {
  it("creates and submits a request", async () => {
    createPurchaseRequest.mockResolvedValue({ id: "request-1" });
    submitPurchaseRequest.mockResolvedValue({ id: "request-1" });

    render(
      <QueryClientProvider client={new QueryClient()}>
        <RequestForm defaultDepartment="Operations" />
      </QueryClientProvider>,
    );

    await userEvent.type(screen.getByLabelText(/supplier/i), "Atlas Packaging");
    await userEvent.type(screen.getByLabelText(/justification/i), "Need boxes for outbound shipments");
    await userEvent.type(screen.getByPlaceholderText(/description/i), "Boxes");
    await userEvent.type(screen.getByPlaceholderText(/material code/i), "MAT-001");
    await userEvent.click(screen.getByRole("button", { name: /create and submit/i }));

    await waitFor(() => expect(createPurchaseRequest).toHaveBeenCalled());
    expect(submitPurchaseRequest).toHaveBeenCalledWith("request-1");
  });
});
