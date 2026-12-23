import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { ErrorPage } from "@/pages/ErrorPage";

describe("ErrorPage", () => {
  it("displays custom error message", () => {
    render(
      <MemoryRouter>
        <ErrorPage message="Simulated render failure" />
      </MemoryRouter>
    );
    expect(screen.getByText("Application Error")).toBeInTheDocument();
    expect(screen.getByText("Simulated render failure")).toBeInTheDocument();
  });
});
