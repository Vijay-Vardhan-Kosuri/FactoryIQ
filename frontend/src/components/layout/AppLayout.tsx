import React, { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  Cpu,
  DollarSign,
  Factory as FactoryIcon,
  FileSpreadsheet,
  Gauge,
  LayoutDashboard,
  LogOut,
  Menu,
  Radio,
  Settings,
  ShieldCheck,
  User as UserIcon,
  Wrench,
  X,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { notificationsApi } from "../../api/services";

interface NavItem {
  to: string;
  label: string;
  permission?: string;
  icon: React.ReactNode;
}

const NAV_ITEMS: NavItem[] = [
  { to: "/", label: "Executive Dashboard", permission: "dashboard.view", icon: <LayoutDashboard className="h-4 w-4" /> },
  { to: "/production", label: "Production Live", permission: "production.view", icon: <Activity className="h-4 w-4" /> },
  { to: "/factories", label: "Factories & Lines", permission: "factories.view", icon: <FactoryIcon className="h-4 w-4" /> },
  { to: "/machines", label: "Machine Analytics", permission: "machines.view", icon: <Cpu className="h-4 w-4" /> },
  { to: "/sensors", label: "IoT & Sensors", permission: "sensors.view", icon: <Radio className="h-4 w-4" /> },
  { to: "/predictive", label: "Predictive ML", permission: "predictive.view", icon: <Gauge className="h-4 w-4" /> },
  { to: "/costs", label: "Cost Analysis", permission: "costs.view", icon: <DollarSign className="h-4 w-4" /> },
  { to: "/quality", label: "Quality & Defects", permission: "quality.view", icon: <ShieldCheck className="h-4 w-4" /> },
  { to: "/downtime", label: "Downtime & Risk", permission: "downtime.view", icon: <AlertTriangle className="h-4 w-4" /> },
  { to: "/maintenance", label: "Maintenance Orders", permission: "maintenance.view", icon: <Wrench className="h-4 w-4" /> },
  { to: "/reports", label: "BI & Reports", permission: "reports.view", icon: <FileSpreadsheet className="h-4 w-4" /> },
  { to: "/admin", label: "Admin & RBAC", permission: "users.manage", icon: <Settings className="h-4 w-4" /> },
];

export const AppLayout: React.FC = () => {
  const { user, logout, hasPermission } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);

  const { data: notifData } = useQuery({
    queryKey: ["notifications"],
    queryFn: async () => (await notificationsApi.list()).data,
    refetchInterval: 30000,
  });

  const unreadCount = notifData?.results.filter((n) => !n.is_read).length ?? 0;

  const handleLogout = async () => {
    await logout();
    showToast("info", "Signed out", "Your session has been terminated.");
    navigate("/login");
  };

  const handleMarkAllRead = async () => {
    await notificationsApi.markAllRead();
    await queryClient.invalidateQueries({ queryKey: ["notifications"] });
    showToast("success", "Notifications cleared");
  };

  const visibleItems = NAV_ITEMS.filter((item) => !item.permission || hasPermission(item.permission));

  return (
    <div className="min-h-screen flex bg-slate-50">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-64 bg-slate-900 text-slate-100 flex flex-col transition-transform lg:static lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="h-14 px-4 flex items-center justify-between border-b border-slate-800">
          <div className="flex items-center gap-2.5">
            <div className="h-8 w-8 rounded bg-blue-600 flex items-center justify-center">
              <BarChart3 className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="text-sm font-bold tracking-tight text-white">FactoryIQ</div>
              <div className="text-[10px] uppercase tracking-wider text-slate-400">Industrial Analytics</div>
            </div>
          </div>
          <button
            type="button"
            className="lg:hidden text-slate-400 hover:text-white"
            onClick={() => setSidebarOpen(false)}
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
          {visibleItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-blue-600 text-white"
                    : "text-slate-300 hover:bg-slate-800 hover:text-white"
                }`
              }
            >
              {item.icon}
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-3 border-t border-slate-800 text-xs text-slate-400">
          <div className="font-medium text-slate-200 truncate">{user?.full_name}</div>
          <div className="truncate">{user?.roles[0]?.name || "Authenticated User"}</div>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 bg-white border-b border-slate-200 px-4 lg:px-6 flex items-center justify-between sticky top-0 z-30">
          <button
            type="button"
            className="lg:hidden p-1.5 rounded text-slate-600 hover:bg-slate-100"
            onClick={() => setSidebarOpen(true)}
            aria-label="Open navigation"
          >
            <Menu className="h-5 w-5" />
          </button>

          <div className="hidden sm:flex items-center gap-2 text-xs text-slate-500">
            <span className="inline-block h-2 w-2 rounded-full bg-emerald-500" />
            <span>Operational Telemetry Connected</span>
          </div>

          <div className="flex items-center gap-3 relative">
            <button
              type="button"
              onClick={() => setNotifOpen((v) => !v)}
              className="relative p-2 rounded-md text-slate-600 hover:bg-slate-100"
              aria-label="Notifications"
            >
              <Bell className="h-5 w-5" />
              {unreadCount > 0 && (
                <span className="absolute top-1 right-1 h-4 min-w-[16px] px-1 rounded-full bg-rose-600 text-white text-[10px] font-bold flex items-center justify-center">
                  {unreadCount}
                </span>
              )}
            </button>

            {notifOpen && (
              <div className="absolute right-0 top-12 w-80 bg-white rounded-lg border border-slate-200 shadow-lg z-50">
                <div className="flex items-center justify-between px-4 py-2.5 border-b border-slate-200">
                  <span className="text-xs font-semibold text-slate-800">Alerts & Notifications</span>
                  <button
                    type="button"
                    onClick={handleMarkAllRead}
                    className="text-xs text-blue-600 hover:underline"
                  >
                    Mark all read
                  </button>
                </div>
                <div className="max-h-72 overflow-y-auto divide-y divide-slate-100">
                  {notifData?.results.length ? (
                    notifData.results.slice(0, 8).map((n) => (
                      <div key={n.id} className={`p-3 text-xs ${n.is_read ? "bg-white" : "bg-blue-50/40"}`}>
                        <div className="font-semibold text-slate-900">{n.title}</div>
                        <div className="text-slate-600 mt-0.5">{n.message}</div>
                      </div>
                    ))
                  ) : (
                    <div className="p-4 text-xs text-slate-500 text-center">No notifications</div>
                  )}
                </div>
              </div>
            )}

            <NavLink
              to="/profile"
              className="flex items-center gap-2 px-2.5 py-1.5 rounded-md text-xs font-medium text-slate-700 hover:bg-slate-100"
            >
              <UserIcon className="h-4 w-4" />
              <span className="hidden md:inline">{user?.username}</span>
            </NavLink>

            <button
              type="button"
              onClick={handleLogout}
              className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-medium text-slate-700 hover:bg-rose-50 hover:text-rose-700"
            >
              <LogOut className="h-4 w-4" />
              <span className="hidden sm:inline">Logout</span>
            </button>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 max-w-[1600px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
