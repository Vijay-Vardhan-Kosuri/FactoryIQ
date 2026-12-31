import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent } from "@testing-library/react";
import { ConfirmDialog } from "../components/common";
import { renderWithProviders } from "../test/testUtils";

describe("ConfirmDialog", () => {
  it("invokes onConfirm and onCancel callbacks", () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();
    renderWithProviders(
      <ConfirmDialog
        open={true}
        title="Archive Factory"
        message="Confirm archive?"
        confirmLabel="Archive"
        onConfirm={onConfirm}
        onCancel={onCancel}
      />
    );
    fireEvent.click(screen.getByText("Archive"));
    expect(onConfirm).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByText("Cancel"));
    expect(onCancel).toHaveBeenCalledTimes(1);
  });
});
