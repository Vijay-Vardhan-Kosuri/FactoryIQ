import { test, expect } from "@playwright/test";

test.describe("Login & Authentication Workflow", () => {
  test("logs in with demo Super Admin credentials and reaches dashboard", async ({ page }) => {
    await page.goto("/login");
    await expect(page.getByText("FactoryIQ Platform")).toBeVisible();
    await page.getByRole("button", { name: "Super Admin" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await expect(page.getByText("Executive Operations Dashboard")).toBeVisible();
  });

  test("rejects invalid credentials with an error banner", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Work Email").fill("admin@factoryiq.io");
    await page.getByLabel("Password").fill("WrongPass123!");
    await page.getByRole("button", { name: "Sign In" }).click();
    await expect(page.getByText(/invalid email or password/i)).toBeVisible();
  });
});
