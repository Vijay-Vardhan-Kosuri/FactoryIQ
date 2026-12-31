import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { PageHeader } from "../components/common";
import { renderWithProviders } from "../test/testUtils";

describe("PageHeader", () => {
  it("renders title, subtitle, and actions", () => {
    renderWithProviders(
      <PageHeader title="Factories" subtitle="Plant overview" actions={<button>New Plant</button>} />
    );
    expect(screen.getByText("Factories")).toBeInTheDocument();
    expect(screen.getByText("Plant overview")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "New Plant" })).toBeInTheDocument();
  });
});
