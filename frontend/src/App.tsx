import React from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { ProtectedRoute } from "@/components/common/PermissionGate";
import { AppLayout } from "@/layouts/AppLayout";
import { AccessDeniedPage } from "@/pages/AccessDeniedPage";
import { AuditLogsPage } from "@/pages/AuditLogsPage";
import { CameraDetailPage } from "@/pages/CameraDetailPage";
import { CamerasPage } from "@/pages/CamerasPage";
import { CongestionPage } from "@/pages/CongestionPage";
import { DashboardPage } from "@/pages/DashboardPage";
import { DensityAnalyticsPage } from "@/pages/DensityAnalyticsPage";
import { DetectionsPage } from "@/pages/DetectionsPage";
import { AppErrorBoundary, ErrorPage } from "@/pages/ErrorPage";
import { ForgotPasswordPage } from "@/pages/ForgotPasswordPage";
import { IncidentsPage } from "@/pages/IncidentsPage";
import { LiveMonitoringPage } from "@/pages/LiveMonitoringPage";
import { LoginPage } from "@/pages/LoginPage";
import { MaintenancePage } from "@/pages/MaintenancePage";
import { NotFoundPage } from "@/pages/NotFoundPage";
import { NotificationsPage } from "@/pages/NotificationsPage";
import { PermissionsPage } from "@/pages/PermissionsPage";
import { PredictionPage } from "@/pages/PredictionPage";
import { ProfilePage } from "@/pages/ProfilePage";
import { RegisterPage } from "@/pages/RegisterPage";
import { ReportsPage } from "@/pages/ReportsPage";
import { RolesPage } from "@/pages/RolesPage";
import { SettingsPage } from "@/pages/SettingsPage";
import { SignalOptimizationPage } from "@/pages/SignalOptimizationPage";
import { SignalRecommendationDetailPage } from "@/pages/SignalRecommendationDetailPage";
import { TrafficMapPage } from "@/pages/TrafficMapPage";
import { UsersPage } from "@/pages/UsersPage";
import { VideoUploadPage } from "@/pages/VideoUploadPage";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

export const App: React.FC = () => {
  return (
    <AppErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
            <Route path="/error" element={<ErrorPage />} />

            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <AppLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<ProtectedRoute permission="dashboard.view"><DashboardPage /></ProtectedRoute>} />
              <Route path="monitoring/live" element={<ProtectedRoute permission="cameras.view"><LiveMonitoringPage /></ProtectedRoute>} />
              <Route path="cameras" element={<ProtectedRoute permission="cameras.view"><CamerasPage /></ProtectedRoute>} />
              <Route path="cameras/:id" element={<ProtectedRoute permission="cameras.view"><CameraDetailPage /></ProtectedRoute>} />
              <Route path="videos" element={<ProtectedRoute permission="videos.upload"><VideoUploadPage /></ProtectedRoute>} />
              <Route path="detections" element={<ProtectedRoute permission="detections.view"><DetectionsPage /></ProtectedRoute>} />
              <Route path="density" element={<ProtectedRoute permission="density.view"><DensityAnalyticsPage /></ProtectedRoute>} />
              <Route path="congestion" element={<ProtectedRoute permission="congestion.view"><CongestionPage /></ProtectedRoute>} />
              <Route path="predictions" element={<ProtectedRoute permission="predictions.view"><PredictionPage /></ProtectedRoute>} />
              <Route path="signals" element={<ProtectedRoute permission="signals.view"><SignalOptimizationPage /></ProtectedRoute>} />
              <Route path="signals/:id" element={<ProtectedRoute permission="signals.view"><SignalRecommendationDetailPage /></ProtectedRoute>} />
              <Route path="map" element={<ProtectedRoute permission="cameras.view"><TrafficMapPage /></ProtectedRoute>} />
              <Route path="incidents" element={<ProtectedRoute permission="incidents.view"><IncidentsPage /></ProtectedRoute>} />
              <Route path="notifications" element={<ProtectedRoute permission="notifications.view"><NotificationsPage /></ProtectedRoute>} />
              <Route path="reports" element={<ProtectedRoute permission="reports.view"><ReportsPage /></ProtectedRoute>} />
              <Route path="maintenance" element={<ProtectedRoute permission="maintenance.view"><MaintenancePage /></ProtectedRoute>} />
              <Route path="admin/users" element={<ProtectedRoute permission="users.view"><UsersPage /></ProtectedRoute>} />
              <Route path="admin/roles" element={<ProtectedRoute permission="roles.view"><RolesPage /></ProtectedRoute>} />
              <Route path="admin/permissions" element={<ProtectedRoute permission="roles.view"><PermissionsPage /></ProtectedRoute>} />
              <Route path="admin/audit-logs" element={<ProtectedRoute permission="audit.view"><AuditLogsPage /></ProtectedRoute>} />
              <Route path="admin/settings" element={<ProtectedRoute permission="settings.view"><SettingsPage /></ProtectedRoute>} />
              <Route path="profile" element={<ProfilePage />} />
              <Route path="access-denied" element={<AccessDeniedPage />} />
              <Route path="*" element={<NotFoundPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </QueryClientProvider>
    </AppErrorBoundary>
  );
};

export default App;
