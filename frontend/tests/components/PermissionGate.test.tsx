import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { PermissionGate } from "@/components/common/PermissionGate";

vi.mock("@/store/authStore", () => ({
  useAuthStore: () => ({
    hasPermission: (code: string) => code === "cameras.view",
  }),
}));

describe("PermissionGate", () => {
  it("renders children when permission is granted and fallback when denied", () => {
    render(
      <>
        <PermissionGate permission="cameras.view">
          <span>Visible Camera Panel</span>
        </PermissionGate>
        <PermissionGate permission="signals.approve" fallback={<span>Restricted</span>}>
          <span>Approve Button</span>
        </PermissionGate>
      </>
    );
    expect(screen.getByText("Visible Camera Panel")).toBeInTheDocument();
    expect(screen.queryByText("Approve Button")).not.toBeInTheDocument();
    expect(screen.getByText("Restricted")).toBeInTheDocument();
  });
});
