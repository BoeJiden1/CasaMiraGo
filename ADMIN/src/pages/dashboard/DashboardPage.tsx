
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import {
  Users,
  ClipboardCheck,
  House,
  Clock,
  ArrowUpRight,
} from "lucide-react";

import { authService } from "../../services/authService";
import {
  dashboardService,
  type DashboardStats,
} from "../../services/dashboardService";

import "./DashboardPage.css";

function DashboardPage() {
  const admin = authService.getAdmin();
  const navigate = useNavigate();

  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchStats = async () => {
      try {
        setLoading(true);
        setError("");

        const data = await dashboardService.getStats();
        setStats(data);
      } catch (err: any) {
        setError(
          err.response?.data?.error ||
            err.response?.data?.detail ||
            "Unable to load dashboard statistics."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  return (
    <div className="dashboard-page">
      {/* Welcome Section */}
      <section className="dashboard-welcome">
        <div>
          <span className="dashboard-welcome-label">OVERVIEW</span>

          <h2>Welcome back, {admin?.username || "Admin"}!</h2>

          <p>
            Here's what's happening with your community today.
          </p>
        </div>

        <div className="dashboard-welcome-date">
          <Clock size={16} />
          <span>Superadmin Overview</span>
        </div>
      </section>

      {/* Error Message */}
      {error && (
        <div className="dashboard-error">
          {error}
        </div>
      )}

      {/* Statistics */}
      <section className="dashboard-stats-grid">
        <div className="dashboard-stat-card">
          <div className="dashboard-stat-top">
            <span>Total Residents</span>

            <div className="dashboard-stat-icon green">
              <Users size={20} />
            </div>
          </div>

          <h3>
            {loading ? "..." : stats?.total_residents ?? "—"}
          </h3>

          <p>Registered residents</p>
        </div>

        <div className="dashboard-stat-card">
          <div className="dashboard-stat-top">
            <span>Pending Applications</span>

            <div className="dashboard-stat-icon orange">
              <ClipboardCheck size={20} />
            </div>
          </div>

          <h3>
            {loading ? "..." : stats?.pending_applications ?? "—"}
          </h3>

          <p>Awaiting verification</p>
        </div>

        <div className="dashboard-stat-card">
          <div className="dashboard-stat-top">
            <span>Approved Residents</span>

            <div className="dashboard-stat-icon blue">
              <Users size={20} />
            </div>
          </div>

          <h3>
            {loading ? "..." : stats?.approved_residents ?? "—"}
          </h3>

          <p>Verified residents</p>
        </div>

        <div className="dashboard-stat-card">
          <div className="dashboard-stat-top">
            <span>Total Households</span>

            <div className="dashboard-stat-icon purple">
              <House size={20} />
            </div>
          </div>

          <h3>
            {loading ? "..." : stats?.total_households ?? "—"}
          </h3>

          <p>Registered households</p>
        </div>
      </section>

      {/* Dashboard Content */}
      <section className="dashboard-content-grid">
        {/* Recent Applications */}
        <div className="dashboard-content-card">
          <div className="dashboard-content-card-header">
            <div>
              <h3>Recent Applications</h3>
              <p>Latest resident verification requests</p>
            </div>

            <button
              className="dashboard-view-all"
              onClick={() => navigate("/applications")}
            >
              View all
              <ArrowUpRight size={16} />
            </button>
          </div>

          <div className="dashboard-empty-state">
            <div className="dashboard-empty-icon">
              <ClipboardCheck size={25} />
            </div>

            <strong>No applications displayed yet</strong>

            <p>
              Resident application records will appear here once
              connected to the dashboard.
            </p>
          </div>
        </div>

        {/* System Overview */}
        <div className="dashboard-content-card">
          <div className="dashboard-content-card-header">
            <div>
              <h3>System Overview</h3>
              <p>CasaMiraGo administration</p>
            </div>
          </div>

          <div className="dashboard-activity-item">
            <div className="dashboard-activity-dot" />

            <div>
              <strong>Admin Portal</strong>
              <p>
                Successfully connected to the administrator login flow.
              </p>
            </div>
          </div>

          <div className="dashboard-activity-item">
            <div className="dashboard-activity-dot" />

            <div>
              <strong>Resident Verification</strong>
              <p>
                Application management is available in the admin portal.
              </p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}

export default DashboardPage;
