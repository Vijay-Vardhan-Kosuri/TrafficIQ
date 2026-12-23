import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { SignalOptimizationPage } from "@/pages/SignalOptimizationPage";

vi.mock("@/services/api", () => ({
  api: {
    get: vi.fn().mockResolvedValue({ data: { results: [] } }),
    post: vi.fn().mockResolvedValue({ data: {} }),
  },
  extractErrorMessage: () => "Error",
}));

vi.mock("@/store/authStore", () => ({
  useAuthStore: () => ({
    hasPermission: () => true,
  }),
}));

describe("SignalOptimizationPage", () => {
  it("renders human-in-the-loop safety notice and signal tables", () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <SignalOptimizationPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(screen.getByText("Intelligent Signal Optimization")).toBeInTheDocument();
    expect(screen.getByText(/simulation mode/i)).toBeInTheDocument();
  });
});
