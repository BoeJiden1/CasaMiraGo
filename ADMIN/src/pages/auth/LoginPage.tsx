
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ShieldCheck,
  Eye,
  EyeOff,
  LockKeyhole,
  UserRound,
  ArrowRight,
} from "lucide-react";

import "./LoginPage.css";
import { authService } from "../../services/authService";

function LoginPage() {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();

    setError("");

    if (!username.trim() || !password) {
      setError("Please enter your username and password.");
      return;
    }

    try {
      setLoading(true);

      await authService.login({
        username: username.trim(),
        password,
      });

      navigate("/dashboard");
    } catch (err: any) {
      const responseError = err.response?.data?.error;
      const detail = err.response?.data?.detail;

      const validationError =
        err.response?.data?.username?.[0] ||
        err.response?.data?.password?.[0];

      setError(
        responseError ||
          validationError ||
          detail ||
          "Unable to sign in. Please check your credentials or try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <section className="login-brand">
        <div className="brand-content">
          <div className="brand-logo">
            <ShieldCheck size={32} />
          </div>

          <p className="brand-label">CASAMIRA SOUTH</p>

          <h1>
            Managing communities,
            <br />
            made simpler.
          </h1>

          <p className="brand-description">
            A centralized resident management platform designed to make
            community administration more organized, efficient, and accessible.
          </p>

          <div className="brand-divider" />

          <p className="brand-footer">RESIDENT MANAGEMENT SYSTEM</p>
        </div>

        <div className="brand-bottom">
          <span>CASAMIRAGO</span>
          <span>ADMINISTRATION PORTAL</span>
        </div>
      </section>

      <section className="login-section">
        <div className="login-container">
          <div className="mobile-brand">
            <ShieldCheck size={30} />
            <span>CasaMiraGo</span>
          </div>

          <div className="login-heading">
            <span className="login-eyebrow">ADMINISTRATION</span>
            <h2>Welcome back</h2>
            <p>
              Sign in to access the CasaMiraGo administration portal.
            </p>
          </div>

          <form onSubmit={handleLogin}>
            <div className="form-group">
              <label htmlFor="username">Username</label>

              <div className="input-wrapper">
                <UserRound size={19} />

                <input
                  id="username"
                  type="text"
                  placeholder="Enter your username"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  autoComplete="username"
                />
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>

              <div className="input-wrapper">
                <LockKeyhole size={19} />

                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  autoComplete="current-password"
                />

                <button
                  type="button"
                  className="password-toggle"
                  onClick={() => setShowPassword(!showPassword)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                >
                  {showPassword ? (
                    <EyeOff size={19} />
                  ) : (
                    <Eye size={19} />
                  )}
                </button>
              </div>
            </div>

            {error && <div className="login-error">{error}</div>}

            <button
              type="submit"
              className="login-button"
              disabled={loading}
            >
              <span>
                {loading ? "Signing in..." : "Sign in to dashboard"}
              </span>

              {!loading && <ArrowRight size={19} />}
            </button>
          </form>

          <div className="login-security">
            <ShieldCheck size={17} />
            <span>Secure administrator access</span>
          </div>

          <p className="login-copyright">
            © 2026 CasaMiraGo. All rights reserved.
          </p>
        </div>
      </section>
    </div>
  );
}

export default LoginPage;
