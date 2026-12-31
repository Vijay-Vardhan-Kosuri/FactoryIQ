import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider } from "./context/AuthContext";
import { ToastProvider } from "./context/ToastContext";
import { AppLayout } from "./components/layout/AppLayout";
import { ProtectedRoute } from "./components/layout/ProtectedRoute";
import { LoginPage } from "./features/auth/LoginPage";
import { RegisterPage } from "./features/auth/RegisterPage";
import { ProfilePage } from "./features/auth/ProfilePage";
import { ExecutiveDashboardPage } from "./features/dashboard/ExecutiveDashboardPage";
import { ProductionMonitoringPage } from "./features/production/ProductionMonitoringPage";
import { FactoriesPage } from "./features/factories/FactoriesPage";
import { MachinesPage } from "./features/machines/MachinesPage";
import { SensorsPage } from "./features/sensors/SensorsPage";
import { PredictiveMaintenancePage } from "./features/predictive/PredictiveMaintenancePage";
import { CostAnalysisPage } from "./features/cost/CostAnalysisPage";
import { QualityAnalysisPage } from "./features/quality/QualityAnalysisPage";
import { DowntimeAnalysisPage } from "./features/downtime/DowntimeAnalysisPage";
import { MaintenancePage } from "./features/maintenance/MaintenancePage";
import { ReportsPage } from "./features/reporting/ReportsPage";
import { AdminPage } from "./features/admin/AdminPage";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route
        path="/"
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route
          index
          element={
            <ProtectedRoute permission="dashboard.view">
              <ExecutiveDashboardPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="production"
          element={
            <ProtectedRoute permission="production.view">
              <ProductionMonitoringPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="factories"
          element={
            <ProtectedRoute permission="factories.view">
              <FactoriesPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="machines"
          element={
            <ProtectedRoute permission="machines.view">
              <MachinesPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="sensors"
          element={
            <ProtectedRoute permission="sensors.view">
              <SensorsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="predictive"
          element={
            <ProtectedRoute permission="predictive.view">
              <PredictiveMaintenancePage />
            </ProtectedRoute>
          }
        />
        <Route
          path="costs"
          element={
            <ProtectedRoute permission="costs.view">
              <CostAnalysisPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="quality"
          element={
            <ProtectedRoute permission="quality.view">
              <QualityAnalysisPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="downtime"
          element={
            <ProtectedRoute permission="downtime.view">
              <DowntimeAnalysisPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="maintenance"
          element={
            <ProtectedRoute permission="maintenance.view">
              <MaintenancePage />
            </ProtectedRoute>
          }
        />
        <Route
          path="reports"
          element={
            <ProtectedRoute permission="reports.view">
              <ReportsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="admin"
          element={
            <ProtectedRoute permission="users.manage">
              <AdminPage />
            </ProtectedRoute>
          }
        />
        <Route path="profile" element={<ProfilePage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <AppRoutes />
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </QueryClientProvider>
  );
}
