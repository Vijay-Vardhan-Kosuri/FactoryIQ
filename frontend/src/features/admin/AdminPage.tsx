import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Shield, UserCheck } from "lucide-react";
import { authApi, factoriesApi, rbacApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { LoadingSpinner, Modal, PageHeader, StatusBadge } from "../../components/common";
import { useToast } from "../../context/ToastContext";
import { formatDateTime } from "../../utils/formatters";

export const AdminPage: React.FC = () => {
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [tab, setTab] = useState<"users" | "roles" | "audit">("users");
  const [assignModal, setAssignModal] = useState(false);
  const [userModal, setUserModal] = useState(false);

  const [selectedUser, setSelectedUser] = useState("");
  const [selectedRole, setSelectedRole] = useState("");
  const [selectedFactory, setSelectedFactory] = useState("");

  const [newEmail, setNewEmail] = useState("");
  const [newUsername, setNewUsername] = useState("");
  const [newPassword, setNewPassword] = useState("Demo@2026!");

  const { data: users, isLoading } = useQuery({
    queryKey: ["admin-users"],
    queryFn: async () => (await authApi.listUsers()).data,
  });

  const { data: roles } = useQuery({
    queryKey: ["rbac-roles"],
    queryFn: async () => (await rbacApi.listRoles()).data,
  });

  const { data: factories } = useQuery({
    queryKey: ["factories-list"],
    queryFn: async () => (await factoriesApi.list()).data,
  });

  const { data: auditLogs } = useQuery({
    queryKey: ["audit-logs"],
    queryFn: async () => (await rbacApi.listAuditLogs()).data,
  });

  const toggleActiveMutation = useMutation({
    mutationFn: (id: string) => authApi.toggleUserActive(id),
    onSuccess: () => {
      showToast("success", "User activation status updated");
      void queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: (err) => showToast("error", "Action failed", getApiErrorMessage(err)),
  });

  const createUserMutation = useMutation({
    mutationFn: () => authApi.createUser({ email: newEmail, username: newUsername, password: newPassword }),
    onSuccess: () => {
      showToast("success", "User created");
      setUserModal(false);
      setNewEmail("");
      setNewUsername("");
      void queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: (err) => showToast("error", "User creation failed", getApiErrorMessage(err)),
  });

  const assignRoleMutation = useMutation({
    mutationFn: () =>
      rbacApi.assignRole({
        user: selectedUser,
        role: selectedRole,
        factory: selectedFactory || null,
      }),
    onSuccess: () => {
      showToast("success", "Role assigned to user");
      setAssignModal(false);
      void queryClient.invalidateQueries({ queryKey: ["admin-users"] });
      void queryClient.invalidateQueries({ queryKey: ["audit-logs"] });
    },
    onError: (err) => showToast("error", "Assignment failed", getApiErrorMessage(err)),
  });

  return (
    <div>
      <PageHeader
        title="Administration, RBAC & Audit Logs"
        subtitle="Manage platform users, role-based access control, factory isolation, and security audit trails."
        actions={
          <>
            <button
              type="button"
              onClick={() => setAssignModal(true)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 rounded-md hover:bg-slate-50"
            >
              <Shield className="h-3.5 w-3.5" /> Assign Role
            </button>
            <button
              type="button"
              onClick={() => setUserModal(true)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              <Plus className="h-3.5 w-3.5" /> Create User
            </button>
          </>
        }
      />

      <div className="flex gap-2 mb-4">
        {(["users", "roles", "audit"] as const).map((t) => (
          <button
            key={t}
            type="button"
            onClick={() => setTab(t)}
            className={`px-3.5 py-1.5 text-xs font-semibold rounded-md capitalize ${
              tab === t ? "bg-slate-900 text-white" : "bg-white border border-slate-200 text-slate-700"
            }`}
          >
            {t === "audit" ? "Audit Logs" : t}
          </button>
        ))}
      </div>

      <div className="bg-white rounded-lg border border-slate-200 overflow-x-auto">
        {isLoading ? (
          <LoadingSpinner />
        ) : tab === "users" ? (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b text-slate-500 uppercase">
              <tr>
                <th className="px-4 py-3">User</th>
                <th className="px-4 py-3">Job Title</th>
                <th className="px-4 py-3">Roles & Scope</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users?.results.map((u) => (
                <tr key={u.id}>
                  <td className="px-4 py-3">
                    <div className="font-semibold text-slate-900">{u.full_name}</div>
                    <div className="text-slate-500">{u.email}</div>
                  </td>
                  <td className="px-4 py-3">{u.job_title || "—"}</td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-1">
                      {u.roles.map((r) => (
                        <StatusBadge key={r.id} status={`${r.name}${r.factory_name ? ` (${r.factory_name})` : ""}`} />
                      ))}
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={u.is_active ? "active" : "offline"} />
                  </td>
                  <td className="px-4 py-3">
                    <button
                      type="button"
                      onClick={() => toggleActiveMutation.mutate(u.id)}
                      className="inline-flex items-center gap-1 px-2 py-1 text-[11px] border rounded hover:bg-slate-50"
                    >
                      <UserCheck className="h-3 w-3" /> {u.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : tab === "roles" ? (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b text-slate-500 uppercase">
              <tr>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Description</th>
                <th className="px-4 py-3">Permissions Count</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {roles?.results.map((r) => (
                <tr key={r.id}>
                  <td className="px-4 py-3 font-semibold">{r.name}</td>
                  <td className="px-4 py-3 text-slate-600">{r.description}</td>
                  <td className="px-4 py-3 font-semibold">{r.permissions.length} permissions</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b text-slate-500 uppercase">
              <tr>
                <th className="px-4 py-3">Action</th>
                <th className="px-4 py-3">Module</th>
                <th className="px-4 py-3">Actor</th>
                <th className="px-4 py-3">Target</th>
                <th className="px-4 py-3">Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {auditLogs?.results.map((a) => (
                <tr key={a.id}>
                  <td className="px-4 py-3 font-semibold">{a.action}</td>
                  <td className="px-4 py-3">{a.module}</td>
                  <td className="px-4 py-3">{a.actor_email || "System"}</td>
                  <td className="px-4 py-3">{a.target_type}</td>
                  <td className="px-4 py-3 text-slate-500">{formatDateTime(a.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <Modal open={userModal} onClose={() => setUserModal(false)} title="Create User">
        <div className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Email</label>
            <input type="email" value={newEmail} onChange={(e) => setNewEmail(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Username</label>
            <input value={newUsername} onChange={(e) => setNewUsername(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Initial Password</label>
            <input type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
          </div>
          <button type="button" onClick={() => createUserMutation.mutate()} className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md">
            Create User
          </button>
        </div>
      </Modal>

      <Modal open={assignModal} onClose={() => setAssignModal(false)} title="Assign Role to User">
        <div className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">User</label>
            <select value={selectedUser} onChange={(e) => setSelectedUser(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
              <option value="">Select User</option>
              {users?.results.map((u) => <option key={u.id} value={u.id}>{u.email}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Role</label>
            <select value={selectedRole} onChange={(e) => setSelectedRole(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
              <option value="">Select Role</option>
              {roles?.results.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Factory Scope (Optional)</label>
            <select value={selectedFactory} onChange={(e) => setSelectedFactory(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
              <option value="">Global (All Factories)</option>
              {factories?.results.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
            </select>
          </div>
          <button type="button" onClick={() => assignRoleMutation.mutate()} className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md">
            Assign Role
          </button>
        </div>
      </Modal>
    </div>
  );
};
