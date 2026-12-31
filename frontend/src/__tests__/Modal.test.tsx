import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent } from "@testing-library/react";
import { Modal } from "../components/common";
import { renderWithProviders } from "../test/testUtils";

describe("Modal", () => {
  it("renders content when open and hides when closed", () => {
    const onClose = vi.fn();
    const { rerender } = renderWithProviders(
      <Modal open={true} onClose={onClose} title="Create Machine">
        <div>Form Body</div>
      </Modal>
    );
    expect(screen.getByText("Create Machine")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Close modal"));
    expect(onClose).toHaveBeenCalledTimes(1);

    rerender(
      <Modal open={false} onClose={onClose} title="Create Machine">
        <div>Form Body</div>
      </Modal>
    );
    expect(screen.queryByText("Create Machine")).not.toBeInTheDocument();
  });
});
