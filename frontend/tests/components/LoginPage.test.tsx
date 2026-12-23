import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { LoginPage } from "@/pages/LoginPage";

describe("LoginPage", () => {
  it("renders login form and demo quick-fill buttons", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    expect(screen.getByText("TrafficIQ")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /sign in/i })).toBeInTheDocument();

    const operatorBtn = screen.getByRole("button", { name: "Traffic Operator" });
    await user.click(operatorBtn);
    expect(screen.getByLabelText(/email address/i)).toHaveValue("operator@traffic-iq.local");
  });
});
