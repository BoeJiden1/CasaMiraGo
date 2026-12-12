
import api from "./api";

export interface PendingApplication {
  id: number;
  person_name: string;
  email: string;
  phone_number: string;
  resident_type: string;
  relationship_to_homeowner: string | null;
  household_number: string | null;
  verification_status: "PENDING" | "APPROVED" | "REJECTED";
  admin_remarks: string | null;
  created_at: string;
}

export interface Household {
  id: number;
  household_number: string;
  phase: string;
  block: string;
  lot: string;
}

export interface HouseholdOwnershipRecord {
  id: number;
  person_id: number;
  person_name: string;
  ownership_type: string;
  verification_status: string;
  admin_remarks: string | null;
  resident_account_exists: boolean;
  resident_id: number | null;
  resident_email: string | null;
  created_at: string;
  updated_at: string;
}

export interface HouseholdOwnershipResponse {
  message: string;
  household: Household & {
    ownership_records: HouseholdOwnershipRecord[];
  };
  ownership_summary: {
    total_records: number;
    approved_records: number;
    pending_records: number;
    rejected_records: number;
    approved_owners: number;
  };
}

export interface ApplicationReviewPayload {
  verification_status: "APPROVED" | "REJECTED";
  admin_remarks?: string;
  verified_homeowner_id?: number | null;
  verified_household_id?: number | null;
}

export const applicationService = {

  async getPendingApplications(): Promise<PendingApplication[]> {
    const response = await api.get<PendingApplication[]>(
      "/admin/residents/pending/"
    );

    return response.data;
  },

  async getHouseholds(): Promise<Household[]> {
    const response = await api.get<Household[]>(
      "/households/"
    );

    return response.data;
  },

  async getHouseholdOwnership(
    householdId: number
  ): Promise<HouseholdOwnershipResponse> {
    const response = await api.get<HouseholdOwnershipResponse>(
      `/admin/households/${householdId}/ownership/`
    );

    return response.data;
  },

  async reviewApplication(
    residentId: number,
    payload: ApplicationReviewPayload
  ) {
    const response = await api.patch(
      `/admin/applications/${residentId}/review/`,
      payload
    );

    return response.data;
  },
};
