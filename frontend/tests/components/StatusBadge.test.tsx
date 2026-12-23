import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "@/components/common/StatusBadge";

describe("StatusBadge", () => {
  it("renders formatted status text and appropriate variant class", () => {
    render(<StatusBadge value="in_progress" />);
    const el = screen.getByText("in progress");
    expect(el).toBeInTheDocument();
    expect(el).toHaveClass("tiq-badge-warning");
  });
});
