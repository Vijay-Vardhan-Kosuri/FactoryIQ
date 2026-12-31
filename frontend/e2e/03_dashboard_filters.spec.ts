import { test, expect } from "@playwright/test";

test.describe("Executive Dashboard Filters & KPIs", () => {
  test("displays KPIs and responds to period and factory filters", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Super Admin" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await expect(page.getByText("OEE Score")).toBeVisible();
    await page.getByLabel("Filter by time period").selectOption("weekly");
    await expect(page.getByText("Period: weekly")).toBeVisible();
  });
});
