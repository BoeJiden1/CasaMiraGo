
import api from "./api";

export interface DashboardStats {
  total_residents: number;
  pending_applications: number;
  approved_residents: number;
  total_households: number;
}

export const dashboardService = {
  async getStats(): Promise<DashboardStats> {
    const response = await api.get<DashboardStats>(
      "/admin/dashboard/stats/"
    );

    return response.data;
  },
};
