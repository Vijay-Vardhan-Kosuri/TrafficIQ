import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { RegisterPage } from "@/pages/RegisterPage";

describe("RegisterPage", () => {
  it("renders registration fields and submit action", () => {
    render(
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>
    );
    expect(screen.getByText("Create TrafficIQ Account")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /register account/i })).toBeInTheDocument();
  });
});
