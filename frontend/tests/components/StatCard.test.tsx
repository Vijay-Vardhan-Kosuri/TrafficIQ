import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatCard } from "@/components/common/StatCard";

describe("StatCard", () => {
  it("displays label, value, and sublabel", () => {
    render(<StatCard label="Monitored Cameras" value={12} sublabel="10 Online" tone="teal" />);
    expect(screen.getByText("Monitored Cameras")).toBeInTheDocument();
    expect(screen.getByText("12")).toBeInTheDocument();
    expect(screen.getByText("10 Online")).toBeInTheDocument();
  });
});
