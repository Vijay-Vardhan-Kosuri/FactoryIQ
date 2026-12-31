import { test, expect } from "@playwright/test";

test.describe("Maintenance & BI Reports Workflow", () => {
  test("previews BI report and switches datasets", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Data Analyst" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByRole("link", { name: "BI & Reports" }).click();
    await expect(page.getByText("Business Intelligence & Reports")).toBeVisible();
    await page.getByLabel("Select report dataset").selectOption("quality_performance");
    await expect(page.getByText("Inspection Code")).toBeVisible();
  });
});
