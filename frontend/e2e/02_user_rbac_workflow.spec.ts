import { test, expect } from "@playwright/test";

test.describe("User Management & RBAC Workflow", () => {
  test("Super Admin can view users, roles, and audit logs", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Super Admin" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByRole("link", { name: "Admin & RBAC" }).click();
    await expect(page.getByText("Administration, RBAC & Audit Logs")).toBeVisible();
    await page.getByRole("button", { name: "roles" }).click();
    await expect(page.getByText("Permissions Count")).toBeVisible();
    await page.getByRole("button", { name: "Audit Logs" }).click();
    await expect(page.getByText("Action")).toBeVisible();
  });
});
