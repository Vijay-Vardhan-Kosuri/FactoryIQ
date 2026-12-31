import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { DataTable } from "../components/common/DataTable";
import { renderWithProviders } from "../test/testUtils";

describe("DataTable", () => {
  it("renders rows and empty text", () => {
    const cols = [{ key: "name", header: "Name", render: (r: { id: string; name: string }) => r.name }];
    const { rerender } = renderWithProviders(
      <DataTable columns={cols} rows={[{ id: "1", name: "CNC-01" }]} />
    );
    expect(screen.getByText("CNC-01")).toBeInTheDocument();

    rerender(<DataTable columns={cols} rows={[]} emptyText="Nothing here" />);
    expect(screen.getByText("Nothing here")).toBeInTheDocument();
  });
});
