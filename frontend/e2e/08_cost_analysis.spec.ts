import { test, expect } from "@playwright/test";

test.describe("Cost Analysis Workflow", () => {
  test("displays actual vs estimated cost breakdown", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Factory Manager" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByRole("link", { name: "Cost Analysis" }).click();
    await expect(page.getByText("Production Cost Analysis")).toBeVisible();
    await expect(page.getByText("Actual vs Estimated Cost by Factory")).toBeVisible();
  });
});
