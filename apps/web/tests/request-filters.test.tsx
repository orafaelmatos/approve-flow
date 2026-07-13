import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { vi } from "vitest";

import { RequestFilters } from "@/features/purchase-requests/request-filters";

describe("RequestFilters", () => {
  it("propagates search and status changes", async () => {
    const onChange = vi.fn();
    render(
      <RequestFilters
        onChange={onChange}
        value={{ search: "", status: "", department: "", priority: "", min_amount: "", max_amount: "" }}
      />,
    );

    await userEvent.type(screen.getByLabelText(/search requests/i), "Atlas");
    await userEvent.selectOptions(screen.getByLabelText(/filter by status/i), "pending_manager");

    expect(onChange).toHaveBeenCalled();
  });
});

