import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { authApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { PageHeader, StatusBadge } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { changePasswordSchema } from "../../schemas";

type PasswordForm = z.infer<typeof changePasswordSchema>;

export const ProfilePage: React.FC = () => {
  const { user, refreshProfile } = useAuth();
  const { showToast } = useToast();
  const [firstName, setFirstName] = useState(user?.first_name || "");
  const [lastName, setLastName] = useState(user?.last_name || "");
  const [jobTitle, setJobTitle] = useState(user?.job_title || "");
  const [saving, setSaving] = useState(false);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<PasswordForm>({ resolver: zodResolver(changePasswordSchema) });

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await authApi.updateProfile({ first_name: firstName, last_name: lastName, job_title: jobTitle });
      await refreshProfile();
      showToast("success", "Profile updated");
    } catch (err) {
      showToast("error", "Update failed", getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const onChangePassword = async (data: PasswordForm) => {
    try {
      await authApi.changePassword(data.old_password, data.new_password);
      showToast("success", "Password changed successfully");
      reset();
    } catch (err) {
      showToast("error", "Password change failed", getApiErrorMessage(err));
    }
  };

  return (
    <div>
      <PageHeader title="User Profile & Security" subtitle="Manage your account details, roles, and password." />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border border-slate-200 p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Profile Details</h2>
          <form onSubmit={handleSaveProfile} className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">First Name</label>
                <input
                  value={firstName}
                  onChange={(e) => setFirstName(e.target.value)}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-md"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">Last Name</label>
                <input
                  value={lastName}
                  onChange={(e) => setLastName(e.target.value)}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-md"
                />
              </div>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Job Title</label>
              <input
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                className="w-full px-3 py-2 text-sm border border-slate-300 rounded-md"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Assigned Roles</label>
              <div className="flex flex-wrap gap-2 mt-1">
                {user?.roles.map((r) => (
                  <StatusBadge key={r.id} status={r.name} />
                ))}
              </div>
            </div>
            <button
              type="submit"
              disabled={saving}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-md"
            >
              {saving ? "Saving..." : "Save Profile"}
            </button>
          </form>
        </div>

        <div className="bg-white rounded-lg border border-slate-200 p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Change Password</h2>
          <form onSubmit={handleSubmit(onChangePassword)} className="space-y-3">
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Current Password</label>
              <input type="password" {...register("old_password")} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-md" />
              {errors.old_password && <p className="text-xs text-rose-600 mt-1">{errors.old_password.message}</p>}
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">New Password</label>
              <input type="password" {...register("new_password")} className="w-full px-3 py-2 text-sm border border-slate-300 rounded-md" />
              {errors.new_password && <p className="text-xs text-rose-600 mt-1">{errors.new_password.message}</p>}
            </div>
            <button
              type="submit"
              disabled={isSubmitting}
              className="px-4 py-2 bg-slate-800 hover:bg-slate-900 text-white text-sm font-medium rounded-md"
            >
              {isSubmitting ? "Updating..." : "Update Password"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
