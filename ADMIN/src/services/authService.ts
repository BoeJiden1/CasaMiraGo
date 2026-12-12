
import api from "./api";

export interface Admin {
  id: number;
  username: string;
  email: string;
  is_superuser: boolean;
}

export interface LoginResponse {
  message: string;
  access: string;
  refresh: string;
  admin: Admin;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export const authService = {
  async login(credentials: LoginCredentials): Promise<LoginResponse> {
    const response = await api.post<LoginResponse>(
      "/admin/login/",
      credentials
    );

    const data = response.data;

    if (!data.admin.is_superuser) {
      throw new Error("Only Superadmin accounts can access this portal.");
    }

    // Keep tokens for this browser session.
    sessionStorage.setItem("access_token", data.access);
    sessionStorage.setItem("refresh_token", data.refresh);
    sessionStorage.setItem("admin", JSON.stringify(data.admin));

    return data;
  },

  logout() {
    sessionStorage.removeItem("access_token");
    sessionStorage.removeItem("refresh_token");
    sessionStorage.removeItem("admin");
  },

  getAdmin(): Admin | null {
    const admin = sessionStorage.getItem("admin");

    if (!admin) {
      return null;
    }

    try {
      return JSON.parse(admin) as Admin;
    } catch {
      this.logout();
      return null;
    }
  },

  getAccessToken(): string | null {
    return sessionStorage.getItem("access_token");
  },
};
