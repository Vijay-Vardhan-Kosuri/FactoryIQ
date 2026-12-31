import { test, expect } from "@playwright/test";

test.describe("Quality Inspection Workflow", () => {
  test("displays defect distribution and quality inspections", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Quality Inspector" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByRole("link", { name: "Quality & Defects" }).click();
    await expect(page.getByText("Defect & Quality Analysis")).toBeVisible();
    await expect(page.getByText("First-Pass Yield")).toBeVisible();
  });
});
