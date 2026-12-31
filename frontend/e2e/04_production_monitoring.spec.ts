import { test, expect } from "@playwright/test";

test.describe("Production Monitoring Workflow", () => {
  test("navigates to production monitoring and opens New Order modal", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Production Mgr" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByRole("link", { name: "Production Live" }).click();
    await expect(page.getByText("Real-Time Production Monitoring")).toBeVisible();
    await page.getByRole("button", { name: "New Order" }).click();
    await expect(page.getByText("Create Production Order")).toBeVisible();
  });
});
