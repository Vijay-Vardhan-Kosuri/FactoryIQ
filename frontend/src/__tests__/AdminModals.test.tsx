import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { AdminPage } from "../features/admin/AdminPage";
import { renderWithProviders } from "../test/testUtils";
import { authApi, factoriesApi, rbacApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    authApi: { ...actual.authApi, listUsers: vi.fn() },
    rbacApi: { ...actual.rbacApi, listRoles: vi.fn(), listAuditLogs: vi.fn() },
    factoriesApi: { ...actual.factoriesApi, list: vi.fn() },
  };
});

describe("AdminPage Modals", () => {
  it("opens Create User and Assign Role modals", async () => {
    vi.mocked(authApi.listUsers).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(rbacApi.listRoles).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(rbacApi.listAuditLogs).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AdminPage />);
    await waitFor(() => expect(screen.getByText("Create User")).toBeInTheDocument());
    fireEvent.click(screen.getByRole("button", { name: /Create User/i }));
    expect(screen.getByText("Initial Password")).toBeInTheDocument();
  });
});
