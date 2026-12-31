import { test, expect } from "@playwright/test";

test.describe("Predictive Maintenance ML Workflow", () => {
  test("runs fleet predictions and displays model disclaimer", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Maintenance Eng" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByRole("link", { name: "Predictive ML" }).click();
    await expect(page.getByText("Model Disclaimer:")).toBeVisible();
    await page.getByRole("button", { name: /Run Fleet Predictions/i }).click();
    await expect(page.getByText(/Fleet predictive maintenance completed/i)).toBeVisible();
  });
});
