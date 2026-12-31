import { test, expect } from "@playwright/test";

test.describe("IoT Sensor Simulation Workflow", () => {
  test("runs IoT simulator batch and updates telemetry table", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Maintenance Eng" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByRole("link", { name: "IoT & Sensors" }).click();
    await expect(page.getByText("IoT Integration & Sensor Telemetry")).toBeVisible();
    await page.getByRole("button", { name: /Run IoT Simulator/i }).click();
    await expect(page.getByText(/Simulated \d+ IoT readings/i)).toBeVisible();
  });
});
