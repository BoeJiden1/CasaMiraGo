
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  LayoutDashboard,
  Users,
  FileCheck,
  House,
  Settings,
  LogOut,
  Menu,
  Bell,
} from "lucide-react";

import { authService } from "../services/authService";
import "./AdminLayout.css";

function AdminLayout() {
  const admin = authService.getAdmin();
  const navigate = useNavigate();

  const handleLogout = () => {
    authService.logout();
    navigate("/", { replace: true });
  };

  return (
    <div className="admin-layout">
      <aside className="admin-sidebar">
        <div className="sidebar-brand">
          <div className="brand-icon">
            <House size={23} />
          </div>

          <div>
            <h2>CasaMiraGo</h2>
            <span>SUPERADMIN PORTAL</span>
          </div>
        </div>

        <div className="sidebar-section-label">MAIN MENU</div>

        <nav className="sidebar-navigation">
          <NavLink to="/dashboard" className={({ isActive }) =>
            isActive ? "sidebar-link active" : "sidebar-link"
          }>
            <LayoutDashboard size={19} />
            <span>Dashboard</span>
          </NavLink>

          <NavLink to="/applications" className={({ isActive }) =>
            isActive ? "sidebar-link active" : "sidebar-link"
          }>
            <FileCheck size={19} />
            <span>Applications</span>
          </NavLink>

          <NavLink to="/residents" className={({ isActive }) =>
            isActive ? "sidebar-link active" : "sidebar-link"
          }>
            <Users size={19} />
            <span>Residents</span>
          </NavLink>
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-section-label">SYSTEM</div>

          <NavLink to="/settings" className={({ isActive }) =>
            isActive ? "sidebar-link active" : "sidebar-link"
          }>
            <Settings size={19} />
            <span>Settings</span>
          </NavLink>

          <button className="sidebar-link logout-link" onClick={handleLogout}>
            <LogOut size={19} />
            <span>Logout</span>
          </button>
        </div>

        <div className="sidebar-footer">
          <div className="sidebar-avatar">
            {admin?.username?.charAt(0).toUpperCase() || "A"}
          </div>

          <div className="sidebar-user-info">
            <strong>{admin?.username || "Administrator"}</strong>
            <span>Superadmin</span>
          </div>
        </div>
      </aside>

      <main className="admin-main">
        <header className="admin-header">
          <div className="header-left">
            <button className="mobile-menu-button" aria-label="Menu">
              <Menu size={22} />
            </button>
            <div>
              <span className="header-label">CASAMIRA SOUTH</span>
              <p>Resident Management System</p>
            </div>
          </div>

          <div className="header-right">
            <button className="notification-button" aria-label="Notifications">
              <Bell size={20} />
            </button>

            <div className="header-admin">
              <div className="header-avatar">
                {admin?.username?.charAt(0).toUpperCase() || "A"}
              </div>
              <div>
                <strong>{admin?.username || "Administrator"}</strong>
                <span>Superadmin</span>
              </div>
            </div>
          </div>
        </header>

        <section className="admin-content">
          <Outlet />
        </section>
      </main>
    </div>
  );
}

export default AdminLayout;
