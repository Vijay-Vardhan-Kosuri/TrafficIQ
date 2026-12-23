import React from "react";
import { Link, Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  Camera,
  Cpu,
  FileSpreadsheet,
  GitBranch,
  LayoutDashboard,
  LogOut,
  MapPin,
  Settings,
  Shield,
  ShieldAlert,
  Sliders,
  TrafficCone,
  Upload,
  UserCheck,
  Users,
  Wrench,
} from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import { useTrafficWebSocket } from "@/hooks/useWebSocket";

interface NavItem {
  label: string;
  path: string;
  icon: React.ReactNode;
  permission?: string;
}

const NAV_SECTIONS: { title: string; items: NavItem[] }[] = [
  {
    title: "Operations",
    items: [
      {
        label: "Dashboard",
        path: "/",
        icon: <LayoutDashboard size={17} />,
        permission: "dashboard.view",
      },
      {
        label: "Live Monitoring",
        path: "/monitoring/live",
        icon: <Activity size={17} />,
        permission: "cameras.view",
      },
      {
        label: "Interactive Map",
        path: "/map",
        icon: <MapPin size={17} />,
        permission: "cameras.view",
      },
      {
        label: "Incidents",
        path: "/incidents",
        icon: <AlertTriangle size={17} />,
        permission: "incidents.view",
      },
      {
        label: "Notifications",
        path: "/notifications",
        icon: <Bell size={17} />,
        permission: "notifications.view",
      },
    ],
  },
  {
    title: "Vision & Analytics",
    items: [
      {
        label: "Cameras",
        path: "/cameras",
        icon: <Camera size={17} />,
        permission: "cameras.view",
      },
      {
        label: "Video Processing",
        path: "/videos",
        icon: <Upload size={17} />,
        permission: "videos.upload",
      },
      {
        label: "Vehicle Detections",
        path: "/detections",
        icon: <Cpu size={17} />,
        permission: "detections.view",
      },
      {
        label: "Density Analytics",
        path: "/density",
        icon: <BarChart3 size={17} />,
        permission: "density.view",
      },
      {
        label: "Congestion",
        path: "/congestion",
        icon: <TrafficCone size={17} />,
        permission: "congestion.view",
      },
      {
        label: "Traffic Prediction",
        path: "/predictions",
        icon: <GitBranch size={17} />,
        permission: "predictions.view",
      },
    ],
  },
  {
    title: "Control & Reporting",
    items: [
      {
        label: "Signal Optimization",
        path: "/signals",
        icon: <Sliders size={17} />,
        permission: "signals.view",
      },
      {
        label: "Reports & Exports",
        path: "/reports",
        icon: <FileSpreadsheet size={17} />,
        permission: "reports.view",
      },
      {
        label: "Maintenance",
        path: "/maintenance",
        icon: <Wrench size={17} />,
        permission: "maintenance.view",
      },
    ],
  },
  {
    title: "Administration",
    items: [
      { label: "Users", path: "/admin/users", icon: <Users size={17} />, permission: "users.view" },
      {
        label: "Roles",
        path: "/admin/roles",
        icon: <UserCheck size={17} />,
        permission: "roles.view",
      },
      {
        label: "Permissions",
        path: "/admin/permissions",
        icon: <Shield size={17} />,
        permission: "roles.view",
      },
      {
        label: "Audit Logs",
        path: "/admin/audit-logs",
        icon: <ShieldAlert size={17} />,
        permission: "audit.view",
      },
      {
        label: "System Settings",
        path: "/admin/settings",
        icon: <Settings size={17} />,
        permission: "settings.view",
      },
    ],
  },
];

export const AppLayout: React.FC = () => {
  const { user, logout, hasPermission, isAuthenticated } = useAuthStore();
  const location = useLocation();
  const navigate = useNavigate();
  const { connected } = useTrafficWebSocket(isAuthenticated);

  const { data: unreadData } = useQuery({
    queryKey: ["notifications-unread-count"],
    queryFn: async () => {
      const res = await api.get("/notifications/?is_read=false");
      return res.data;
    },
    enabled: isAuthenticated && hasPermission("notifications.view"),
    refetchInterval: 30000,
  });

  const unreadCount = unreadData?.count ?? 0;

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="tiq-shell">
      <aside className="tiq-sidebar">
        <div style={{ padding: "18px 20px", borderBottom: "1px solid rgba(255,255,255,0.08)" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div
              style={{
                width: 34,
                height: 34,
                borderRadius: 8,
                backgroundColor: "var(--accent-primary)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontWeight: 800,
                color: "#faf9f6",
              }}
            >
              TQ
            </div>
            <div>
              <div style={{ fontWeight: 700, fontSize: "1.02rem", letterSpacing: "-0.01em" }}>
                TrafficIQ
              </div>
              <div style={{ fontSize: "0.7rem", color: "var(--text-on-sidebar-muted)" }}>
                Intelligent Mobility Ops
              </div>
            </div>
          </div>
        </div>

        <nav style={{ flex: 1, padding: "12px 10px" }}>
          {NAV_SECTIONS.map((section) => {
            const visibleItems = section.items.filter(
              (item) => !item.permission || hasPermission(item.permission)
            );
            if (visibleItems.length === 0) return null;
            return (
              <div key={section.title} style={{ marginBottom: 16 }}>
                <div
                  style={{
                    fontSize: "0.68rem",
                    fontWeight: 700,
                    textTransform: "uppercase",
                    letterSpacing: "0.06em",
                    color: "var(--text-on-sidebar-muted)",
                    padding: "4px 10px 6px",
                  }}
                >
                  {section.title}
                </div>
                {visibleItems.map((item) => {
                  const active =
                    item.path === "/"
                      ? location.pathname === "/"
                      : location.pathname.startsWith(item.path);
                  return (
                    <Link
                      key={item.path}
                      to={item.path}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: 10,
                        padding: "8px 12px",
                        borderRadius: 7,
                        marginBottom: 2,
                        textDecoration: "none",
                        fontSize: "0.86rem",
                        fontWeight: active ? 600 : 400,
                        color: active ? "#faf9f6" : "var(--text-on-sidebar)",
                        backgroundColor: active ? "var(--bg-sidebar-active)" : "transparent",
                      }}
                    >
                      {item.icon}
                      <span>{item.label}</span>
                    </Link>
                  );
                })}
              </div>
            );
          })}
        </nav>

        <div style={{ padding: "12px 14px", borderTop: "1px solid rgba(255,255,255,0.08)" }}>
          <Link
            to="/profile"
            style={{
              display: "block",
              textDecoration: "none",
              color: "var(--text-on-sidebar)",
              marginBottom: 10,
            }}
          >
            <div style={{ fontSize: "0.85rem", fontWeight: 600 }}>
              {user?.full_name || user?.username}
            </div>
            <div style={{ fontSize: "0.72rem", color: "var(--text-on-sidebar-muted)" }}>
              {user?.roles?.[0]?.name || (user?.is_superuser ? "Super Admin" : "Operator")}
            </div>
          </Link>
          <button
            type="button"
            className="tiq-btn tiq-btn-secondary tiq-btn-sm"
            style={{
              width: "100%",
              backgroundColor: "rgba(255,255,255,0.08)",
              color: "#faf9f6",
              borderColor: "rgba(255,255,255,0.14)",
            }}
            onClick={handleLogout}
          >
            <LogOut size={14} /> Sign Out
          </button>
        </div>
      </aside>

      <div className="tiq-main-wrapper">
        <header className="tiq-topbar">
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 6,
                fontSize: "0.78rem",
                fontWeight: 600,
                padding: "4px 10px",
                borderRadius: 999,
                backgroundColor: connected ? "var(--accent-sage-soft)" : "var(--accent-amber-soft)",
                color: connected ? "var(--accent-sage)" : "var(--accent-amber)",
              }}
            >
              <span
                style={{
                  width: 7,
                  height: 7,
                  borderRadius: "50%",
                  backgroundColor: connected ? "var(--accent-sage)" : "var(--accent-amber)",
                }}
              />
              {connected ? "Live Stream Connected" : "Polling Sync Active"}
            </span>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <Link
              to="/notifications"
              style={{
                position: "relative",
                color: "var(--text-primary)",
                display: "inline-flex",
                alignItems: "center",
                textDecoration: "none",
              }}
              aria-label="Notifications"
            >
              <Bell size={19} />
              {unreadCount > 0 && (
                <span
                  style={{
                    position: "absolute",
                    top: -6,
                    right: -8,
                    backgroundColor: "var(--accent-crimson)",
                    color: "#faf9f6",
                    fontSize: "0.65rem",
                    fontWeight: 700,
                    padding: "1px 5px",
                    borderRadius: 999,
                  }}
                >
                  {unreadCount}
                </span>
              )}
            </Link>
            <Link
              to="/profile"
              style={{
                fontSize: "0.84rem",
                fontWeight: 600,
                color: "var(--accent-primary)",
                textDecoration: "none",
              }}
            >
              {user?.email}
            </Link>
          </div>
        </header>

        <main className="tiq-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
