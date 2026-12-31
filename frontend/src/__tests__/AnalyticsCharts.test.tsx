import { describe, it, expect } from "vitest";
import { SimpleBarChart, SimpleLineChart, SimplePieChart } from "../components/charts/AnalyticsCharts";
import { renderWithProviders } from "../test/testUtils";

describe("AnalyticsCharts", () => {
  it("mounts bar, line, and pie chart wrappers without crashing", () => {
    const { container } = renderWithProviders(
      <div>
        <SimpleBarChart data={[{ name: "A", val: 10 }]} xKey="name" bars={[{ key: "val", name: "Val" }]} />
        <SimpleLineChart data={[{ name: "A", val: 10 }]} xKey="name" lines={[{ key: "val", name: "Val" }]} />
        <SimplePieChart data={[{ name: "A", value: 10 }]} />
      </div>
    );
    expect(container).toBeTruthy();
  });
});
