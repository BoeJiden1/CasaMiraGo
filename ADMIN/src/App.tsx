
import { Navigate, Route, Routes, useLocation } from "react-router-dom";

import LoginPage from "./pages/auth/LoginPage";
import DashboardPage from "./pages/dashboard/DashboardPage";
import ApplicationsPage from "./pages/applications/ApplicationsPage";

import AdminLayout from "./layouts/AdminLayout";
import { authService } from "./services/authService";

function App() {
  useLocation();

  const isAuthenticated = Boolean(authService.getAccessToken());

  return (
    <Routes>
      {/* Login */}
      <Route
        path="/"
        element={
          isAuthenticated ? (
            <Navigate to="/dashboard" replace />
          ) : (
            <LoginPage />
          )
        }
      />

      {/* Protected Admin Pages */}
      <Route
        element={
          isAuthenticated ? (
            <AdminLayout />
          ) : (
            <Navigate to="/" replace />
          )
        }
      >
        <Route path="/dashboard" element={<DashboardPage />} />

        {/* Applications */}
        <Route path="/applications" element={<ApplicationsPage />} />

      </Route>

      {/* Unknown Routes */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;
