import { test, expect } from "@playwright/test";

test.describe("Machine Performance Analytics Workflow", () => {
  test("views fleet OEE chart and machine telemetry table", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Maintenance Eng" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByRole("link", { name: "Machine Analytics" }).click();
    await expect(page.getByText("Machine Performance & OEE Analytics")).toBeVisible();
    await expect(page.getByText("Fleet OEE & Utilization Comparison")).toBeVisible();
  });
});
