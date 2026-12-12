
import { useEffect, useState } from "react";
import { Search, RefreshCw, Eye } from "lucide-react";

import {
  applicationService,
  type PendingApplication,
} from "../../services/applicationService";

import ApplicationDetailModal from "./ApplicationDetailModal";
import "./ApplicationsPage.css";

function ApplicationsPage() {
  const [applications, setApplications] = useState<PendingApplication[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [selectedResidentId, setSelectedResidentId] = useState<number | null>(
    null
  );

  const loadApplications = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await applicationService.getPendingApplications();
      setApplications(data);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to load applications. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadApplications();
  }, []);

  const filteredApplications = applications.filter((application) => {
    const searchValue = search.toLowerCase();

    return (
      application.person_name.toLowerCase().includes(searchValue) ||
      application.email.toLowerCase().includes(searchValue) ||
      (application.household_number || "")
        .toLowerCase()
        .includes(searchValue)
    );
  });

  return (
    <div className="applications-page">
      <div className="applications-header">
        <div>
          <h1>Applications</h1>
          <p>Review and manage resident registration applications.</p>
        </div>

        <button
          className="applications-refresh"
          onClick={loadApplications}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      <div className="applications-summary">
        <div>
          <span>Pending Applications</span>
          <strong>{applications.length}</strong>
        </div>
      </div>

      <div className="applications-card">
        <div className="applications-toolbar">
          <div>
            <h2>Pending Applications</h2>
            <p>Applications waiting for administrator review.</p>
          </div>

          <div className="applications-search">
            <Search size={17} />
            <input
              type="text"
              placeholder="Search name, email, or household..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>
        </div>

        {error && (
          <div className="applications-error">
            {error}
            <button onClick={loadApplications}>Try again</button>
          </div>
        )}

        <div className="applications-table-wrapper">
          <table className="applications-table">
            <thead>
              <tr>
                <th>Resident</th>
                <th>Email</th>
                <th>Resident Type</th>
                <th>Household No.</th>
                <th>Date Submitted</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {loading ? (
                <tr>
                  <td colSpan={7} className="applications-empty">
                    Loading applications...
                  </td>
                </tr>
              ) : filteredApplications.length === 0 ? (
                <tr>
                  <td colSpan={7} className="applications-empty">
                    {search
                      ? "No matching applications found."
                      : "There are no pending applications."}
                  </td>
                </tr>
              ) : (
                filteredApplications.map((application) => (
                  <tr key={application.id}>
                    <td>
                      <strong>{application.person_name}</strong>
                    </td>

                    <td>{application.email}</td>

                    <td>{application.resident_type.replaceAll("_", " ")}</td>

                    <td>{application.household_number || "—"}</td>

                    <td>
                      {new Date(application.created_at).toLocaleDateString()}
                    </td>

                    <td>
                      <span
                        className={`applications-status-badge ${application.verification_status.toLowerCase()}`}
                      >
                        {application.verification_status}
                      </span>
                    </td>

                    <td>
                      <button
                        className="application-view-button"
                        title="View application"
                        onClick={() => setSelectedResidentId(application.id)}
                      >
                        <Eye size={16} />
                        View
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {selectedResidentId !== null && (
        <ApplicationDetailModal
          residentId={selectedResidentId}
          onClose={() => setSelectedResidentId(null)}
          onReviewed={loadApplications}
        />
      )}
    </div>
  );
}

export default ApplicationsPage;
