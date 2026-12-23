import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { AccessDeniedPage } from "@/pages/AccessDeniedPage";

describe("AccessDeniedPage", () => {
  it("renders 403 access denied message and dashboard link", () => {
    render(
      <MemoryRouter>
        <AccessDeniedPage />
      </MemoryRouter>
    );
    expect(screen.getByText(/403 — Access Denied/i)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /return to dashboard/i })).toHaveAttribute("href", "/");
  });
});
