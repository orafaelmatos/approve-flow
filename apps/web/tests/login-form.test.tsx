import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { vi } from "vitest";

import { LoginForm } from "@/features/auth/login-form";

const push = vi.fn();
const login = vi.fn();

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push }),
}));

vi.mock("@/features/auth/auth-context", () => ({
  useAuth: () => ({ login }),
}));

describe("LoginForm", () => {
  it("submits demo credentials and redirects", async () => {
    login.mockResolvedValue(undefined);
    render(<LoginForm />);

    await userEvent.click(screen.getByRole("button", { name: /enter portal/i }));

    await waitFor(() => expect(login).toHaveBeenCalledWith("admin@procureflow.local", "Demo123!"));
    expect(push).toHaveBeenCalledWith("/dashboard");
  });
});

