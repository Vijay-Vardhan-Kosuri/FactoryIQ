import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent } from "@testing-library/react";
import { ErrorBanner } from "../components/common";
import { renderWithProviders } from "../test/testUtils";

describe("ErrorBanner", () => {
  it("renders error message and triggers retry callback", () => {
    const onRetry = vi.fn();
    renderWithProviders(<ErrorBanner message="Network error" onRetry={onRetry} />);
    expect(screen.getByText("Network error")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Retry"));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });
});
