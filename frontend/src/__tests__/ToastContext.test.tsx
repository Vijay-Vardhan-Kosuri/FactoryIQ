import { describe, it, expect } from "vitest";
import { screen, fireEvent } from "@testing-library/react";
import { useToast } from "../context/ToastContext";
import { renderWithProviders } from "../test/testUtils";

const ToastTrigger = () => {
  const { showToast } = useToast();
  return <button onClick={() => showToast("success", "Saved", "Record persisted")}>Trigger</button>;
};

describe("ToastContext", () => {
  it("displays and dismisses toast alert", () => {
    renderWithProviders(<ToastTrigger />);
    fireEvent.click(screen.getByText("Trigger"));
    expect(screen.getByText("Saved")).toBeInTheDocument();
    expect(screen.getByText("Record persisted")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Dismiss notification"));
    expect(screen.queryByText("Saved")).not.toBeInTheDocument();
  });
});
