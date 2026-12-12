
import { useEffect, useState } from "react";
import {
  X,
  Loader2,
  FileText,
  ExternalLink,
  AlertTriangle,
  CheckCircle,
} from "lucide-react";
import api from "../../services/api";
import {
  applicationService,
  type Household,
  type HouseholdOwnershipRecord,
} from "../../services/applicationService";
import "./ApplicationDetailModal.css";

interface ApplicationDetail {
  resident: {
    id: number;
    person_id: number;
    full_name: string;
    email: string;
    phone_number: string;
    resident_type: string;
    relationship_to_homeowner: string | null;
    verification_status: string;
    admin_remarks: string | null;
    created_at: string;
  };
  household: {
    id: number;
    household_number: string;
    address: string;
    phase: string;
    block: string;
    lot: string;
  } | null;
  documents: {
    id: number;
    document_type: string;
    document_name: string;
    document_subject?: string;
    verification_status: string;
    admin_remarks: string | null;
    file_path: string;
    uploaded_by: string;
    reviewed_at: string | null;
    created_at: string;
  }[];
  ownership_records: {
    id: number;
    person_name: string;
    household_number: string;
    ownership_type: string;
    verification_status: string;
    admin_remarks: string | null;
    created_at: string;
  }[];
  authorizations: {
    id: number;
    household_number: string;
    homeowner_name: string;
    relationship_to_homeowner: string;
    authorization_status: string;
    admin_remarks: string | null;
    created_at: string;
  }[];
  representative_application?: {
    id: number;
    application_status: string;
    homeowner_claim: {
      first_name: string;
      middle_name: string | null;
      last_name: string;
      suffix: string | null;
      date_of_birth: string | null;
      gender: string | null;
      phone_number: string | null;
      relationship_to_homeowner: string;
    };
    verified_homeowner: {
      id: number;
      full_name: string;
    } | null;
    verified_household: {
      id: number;
      household_number: string;
    } | null;
    admin_remarks: string | null;
    created_at: string;
  } | null;
}

interface Props {
  residentId: number;
  onClose: () => void;
  onReviewed?: () => void;
}

function getErrorMessage(error: any): string {
  const data = error.response?.data;

  if (!data) {
    return error.message || "Something went wrong. Please try again.";
  }

  if (typeof data.error === "string") return data.error;
  if (typeof data.detail === "string") return data.detail;

  if (typeof data === "object") {
    const firstValue = Object.values(data)[0];

    if (Array.isArray(firstValue)) {
      return String(firstValue[0]);
    }

    if (typeof firstValue === "string") {
      return firstValue;
    }
  }

  return "Something went wrong. Please try again.";
}

function ApplicationDetailModal({
  residentId,
  onClose,
  onReviewed,
}: Props) {
  const [application, setApplication] =
    useState<ApplicationDetail | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [remarks, setRemarks] = useState("");
  const [decisionLoading, setDecisionLoading] = useState(false);
  const [documentLoadingId, setDocumentLoadingId] =
    useState<number | null>(null);

  const [actionError, setActionError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  // Representative approval state
  const [households, setHouseholds] = useState<Household[]>([]);
  const [selectedHouseholdId, setSelectedHouseholdId] = useState("");
  const [ownershipRecords, setOwnershipRecords] =
    useState<HouseholdOwnershipRecord[]>([]);
  const [ownershipLoading, setOwnershipLoading] = useState(false);
  const [ownershipError, setOwnershipError] = useState("");
  const [selectedHomeownerId, setSelectedHomeownerId] = useState("");

  const isRepresentative =
    application?.resident.resident_type === "REPRESENTATIVE";

  const isPending =
    application?.resident.verification_status === "PENDING";

  const homeownerClaim =
    application?.representative_application?.homeowner_claim;

  const existingOwner = ownershipRecords.find(
    (record) => record.ownership_type === "OWNER"
  );

  const hasExistingOwner = Boolean(existingOwner);

  const availableHomeowners = existingOwner
    ? [existingOwner]
    : [];

  const fetchApplication = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get(
        `/admin/applications/${residentId}/`
      );

      const data: ApplicationDetail = response.data.application;

      setApplication(data);
      setRemarks(data.resident.admin_remarks || "");

      if (data.representative_application?.verified_household) {
        setSelectedHouseholdId(
          String(data.representative_application.verified_household.id)
        );
      } else {
        setSelectedHouseholdId("");
      }
    } catch (err: any) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchApplication();
  }, [residentId]);

  // Load households for pending representative applications.
  useEffect(() => {
    if (!isPending || !isRepresentative) return;

    const loadHouseholds = async () => {
      try {
        const data = await applicationService.getHouseholds();
        setHouseholds(data);
      } catch (err: any) {
        setOwnershipError(getErrorMessage(err));
      }
    };

    loadHouseholds();
  }, [isPending, isRepresentative]);

  // Retrieve ownership information whenever the household changes.
  useEffect(() => {
    if (!selectedHouseholdId || !isRepresentative || !isPending) {
      setOwnershipRecords([]);
      setSelectedHomeownerId("");
      setOwnershipError("");
      return;
    }

    const loadOwnership = async () => {
      try {
        setOwnershipLoading(true);
        setOwnershipError("");
        setSelectedHomeownerId("");

        const response =
          await applicationService.getHouseholdOwnership(
            Number(selectedHouseholdId)
          );

        setOwnershipRecords(
          response.household.ownership_records || []
        );
      } catch (err: any) {
        setOwnershipRecords([]);
        setOwnershipError(getErrorMessage(err));
      } finally {
        setOwnershipLoading(false);
      }
    };

    loadOwnership();
  }, [selectedHouseholdId, isRepresentative, isPending]);

  useEffect(() => {
    const handleEscape = (event: KeyboardEvent) => {
      if (event.key === "Escape" && !decisionLoading) {
        onClose();
      }
    };

    document.addEventListener("keydown", handleEscape);
    document.body.style.overflow = "hidden";

    return () => {
      document.removeEventListener("keydown", handleEscape);
      document.body.style.overflow = "";
    };
  }, [onClose, decisionLoading]);

  const handleDocumentPreview = async (documentId: number) => {
    setActionError("");

    const newTab = window.open("", "_blank");

    if (!newTab) {
      setActionError(
        "Your browser blocked the preview window. Please allow pop-ups and try again."
      );
      return;
    }

    newTab.document.write(
      "<p style='font-family:Arial;padding:24px'>Loading document preview...</p>"
    );

    try {
      setDocumentLoadingId(documentId);

      const response = await api.get(
        `/admin/verification-documents/${documentId}/preview/`
      );

      const signedUrl = response.data.document.signed_url;

      if (!signedUrl) {
        throw new Error("The server did not return a document preview URL.");
      }

      newTab.location.href = signedUrl;
    } catch (err: any) {
      newTab.close();
      setActionError(getErrorMessage(err));
    } finally {
      setDocumentLoadingId(null);
    }
  };

  const handleReview = async (
    decision: "APPROVED" | "REJECTED"
  ) => {
    setActionError("");
    setSuccessMessage("");

    if (decision === "REJECTED" && !remarks.trim()) {
      setActionError(
        "Please provide a reason before rejecting this application."
      );
      return;
    }

    if (
      decision === "APPROVED" &&
      isRepresentative &&
      !selectedHouseholdId
    ) {
      setActionError(
        "Please select the household where the representative will reside."
      );
      return;
    }

    if (
      decision === "APPROVED" &&
      isRepresentative &&
      ownershipLoading
    ) {
      setActionError(
        "Please wait while the household ownership information loads."
      );
      return;
    }

    if (
      decision === "APPROVED" &&
      isRepresentative &&
      ownershipError
    ) {
      setActionError(
        "Unable to verify household ownership. Please retry the household lookup."
      );
      return;
    }

    const confirmed = window.confirm(
      decision === "APPROVED"
        ? "Are you sure you want to approve this resident application?"
        : "Are you sure you want to reject this resident application?"
    );

    if (!confirmed) return;

    try {
      setDecisionLoading(true);

      const payload: {
        verification_status: "APPROVED" | "REJECTED";
        admin_remarks: string;
        verified_homeowner_id?: number | null;
        verified_household_id?: number;
      } = {
        verification_status: decision,
        admin_remarks: remarks.trim(),
      };

      if (decision === "APPROVED" && isRepresentative) {
        payload.verified_household_id = Number(selectedHouseholdId);

        // Existing owner must be explicitly selected.
        // If no owner exists, null tells the backend to create
        // the homeowner Person from the verified claim.
        payload.verified_homeowner_id = selectedHomeownerId
          ? Number(selectedHomeownerId)
          : null;
      }

      const response = await applicationService.reviewApplication(
        residentId,
        payload
      );

      const message =
        response.message || "Application reviewed successfully.";

      setSuccessMessage(message);

      // Fetch the actual saved records instead of assuming every
      // related record has the same status.
      await fetchApplication();

      onReviewed?.();
    } catch (err: any) {
      setActionError(getErrorMessage(err));
    } finally {
      setDecisionLoading(false);
    }
  };

  const formatDate = (date: string) =>
    new Date(date).toLocaleString();

  const formatLabel = (value: string) =>
    value.replaceAll("_", " ");

  const claimedHomeownerName = homeownerClaim
    ? [
        homeownerClaim.first_name,
        homeownerClaim.middle_name,
        homeownerClaim.last_name,
        homeownerClaim.suffix,
      ]
        .filter(Boolean)
        .join(" ")
    : "N/A";

  return (
    <div
      className="application-modal-overlay"
      onMouseDown={(event) => {
        if (
          event.target === event.currentTarget &&
          !decisionLoading
        ) {
          onClose();
        }
      }}
    >
      <div className="application-modal">
        <div className="application-modal-header">
          <div>
            <h2>Application Details</h2>
            <p>
              Review resident information and submitted verification
              documents.
            </p>
          </div>

          <button
            className="application-modal-close"
            onClick={onClose}
            disabled={decisionLoading}
            aria-label="Close application details"
          >
            <X size={21} />
          </button>
        </div>

        <div className="application-modal-body">
          {loading ? (
            <div className="application-modal-loading">
              <Loader2
                size={28}
                className="application-modal-spinner"
              />
              <p>Loading application details...</p>
            </div>
          ) : error ? (
            <div className="application-modal-error">{error}</div>
          ) : application ? (
            <>
              {successMessage && (
                <div className="application-modal-success">
                  {successMessage}
                  <p>
                    Final decision:{" "}
                    <strong>
                      {application.resident.verification_status}
                    </strong>
                  </p>
                </div>
              )}

              {actionError && (
                <div className="application-modal-error">
                  {actionError}
                </div>
              )}

              <section className="application-detail-section">
                <div className="application-section-heading">
                  <h3>Resident Information</h3>
                  <span
                    className={`application-status ${application.resident.verification_status.toLowerCase()}`}
                  >
                    {application.resident.verification_status}
                  </span>
                </div>

                <div className="application-detail-grid">
                  <div>
                    <label>Full Name</label>
                    <p>{application.resident.full_name}</p>
                  </div>

                  <div>
                    <label>Email</label>
                    <p>{application.resident.email}</p>
                  </div>

                  <div>
                    <label>Phone Number</label>
                    <p>{application.resident.phone_number}</p>
                  </div>

                  <div>
                    <label>Resident Type</label>
                    <p>{formatLabel(application.resident.resident_type)}</p>
                  </div>

                  <div>
                    <label>Relationship to Homeowner</label>
                    <p>
                      {application.resident.relationship_to_homeowner
                        ? formatLabel(
                            application.resident.relationship_to_homeowner
                          )
                        : "N/A"}
                    </p>
                  </div>

                  <div>
                    <label>Date Submitted</label>
                    <p>{formatDate(application.resident.created_at)}</p>
                  </div>

                  <div className="application-detail-full">
                    <label>Existing Admin Remarks</label>
                    <p>{application.resident.admin_remarks || "None"}</p>
                  </div>
                </div>
              </section>

              {isRepresentative && homeownerClaim && (
                <section className="application-detail-section">
                  <h3>Claimed Homeowner Information</h3>

                  <div className="application-detail-grid">
                    <div>
                      <label>Claimed Homeowner Name</label>
                      <p>{claimedHomeownerName}</p>
                    </div>

                    <div>
                      <label>Date of Birth</label>
                      <p>{homeownerClaim.date_of_birth || "Not provided"}</p>
                    </div>

                    <div>
                      <label>Gender</label>
                      <p>
                        {homeownerClaim.gender
                          ? formatLabel(homeownerClaim.gender)
                          : "Not provided"}
                      </p>
                    </div>

                    <div>
                      <label>Phone Number</label>
                      <p>{homeownerClaim.phone_number || "Not provided"}</p>
                    </div>

                    <div>
                      <label>Relationship to Homeowner</label>
                      <p>
                        {formatLabel(
                          homeownerClaim.relationship_to_homeowner
                        )}
                      </p>
                    </div>
                  </div>

                  {application.representative_application
                    ?.verified_homeowner && (
                    <div className="application-detail-muted">
                      Verified homeowner:{" "}
                      <strong>
                        {
                          application.representative_application
                            .verified_homeowner.full_name
                        }
                      </strong>
                    </div>
                  )}
                </section>
              )}

              <section className="application-detail-section">
                <h3>Household Information</h3>

                {application.household ? (
                  <div className="application-detail-grid">
                    <div>
                      <label>Household Number</label>
                      <p>{application.household.household_number}</p>
                    </div>

                    <div>
                      <label>Address</label>
                      <p>{application.household.address}</p>
                    </div>

                    <div>
                      <label>Phase</label>
                      <p>{application.household.phase}</p>
                    </div>

                    <div>
                      <label>Block</label>
                      <p>{application.household.block}</p>
                    </div>

                    <div>
                      <label>Lot</label>
                      <p>{application.household.lot}</p>
                    </div>
                  </div>
                ) : (
                  <p className="application-detail-muted">
                    No household information available.
                  </p>
                )}
              </section>

              {isRepresentative && isPending && (
                <section className="application-detail-section">
                  <h3>Representative Household Assignment</h3>

                  <p className="application-detail-muted application-assignment-description">
                    Select the household after physically verifying the
                    property and homeowner records.
                  </p>

                  <div className="application-form-field">
                    <label htmlFor="representative-household">
                      Select Household
                    </label>

                    <select
                      id="representative-household"
                      value={selectedHouseholdId}
                      onChange={(event) =>
                        setSelectedHouseholdId(event.target.value)
                      }
                      disabled={decisionLoading}
                    >
                      <option value="">Choose a household...</option>

                      {households.map((household) => (
                        <option
                          key={household.id}
                          value={household.id}
                        >
                          {household.household_number} — Phase{" "}
                          {household.phase}, Block {household.block},
                          Lot {household.lot}
                        </option>
                      ))}
                    </select>
                  </div>

                  {ownershipLoading && (
                    <div className="application-ownership-loading">
                      <Loader2
                        size={17}
                        className="application-modal-spinner"
                      />
                      Checking household ownership...
                    </div>
                  )}

                  {ownershipError && (
                    <div className="application-ownership-warning">
                      <AlertTriangle size={18} />
                      <span>{ownershipError}</span>
                    </div>
                  )}

                  {selectedHouseholdId &&
                    !ownershipLoading &&
                    !ownershipError && (
                      <>
                        {hasExistingOwner ? (
                          <div className="application-ownership-warning">
                            <AlertTriangle size={18} />
                            <div>
                              <strong>
                                This household already has an owner.
                              </strong>
                              <p>
                                {existingOwner?.person_name} —{" "}
                                {existingOwner?.verification_status}
                              </p>
                              <p>
                                Under the one-owner-per-household policy,
                                another homeowner cannot be created here.
                              </p>
                            </div>
                          </div>
                        ) : (
                          <div className="application-ownership-available">
                            <CheckCircle size={18} />
                            <div>
                              <strong>No owner record found.</strong>
                              <p>
                                The homeowner can be created from the
                                claimed information after manual
                                verification.
                              </p>
                            </div>
                          </div>
                        )}
                      </>
                    )}
                </section>
              )}

              <section className="application-detail-section">
                <h3>Ownership Records</h3>

                {application.ownership_records.length === 0 ? (
                  <p className="application-detail-muted">
                    No ownership records found.
                  </p>
                ) : (
                  application.ownership_records.map((record) => (
                    <div
                      className="application-detail-record"
                      key={record.id}
                    >
                      <div>
                        <label>Homeowner</label>
                        <p>{record.person_name}</p>
                      </div>
                      <div>
                        <label>Household</label>
                        <p>{record.household_number}</p>
                      </div>
                      <div>
                        <label>Ownership Type</label>
                        <p>{formatLabel(record.ownership_type)}</p>
                      </div>
                      <div>
                        <label>Status</label>
                        <p>{record.verification_status}</p>
                      </div>
                      <div>
                        <label>Admin Remarks</label>
                        <p>{record.admin_remarks || "None"}</p>
                      </div>
                    </div>
                  ))
                )}
              </section>

              <section className="application-detail-section">
                <h3>Submitted Documents</h3>

                {application.documents.length === 0 ? (
                  <p className="application-detail-muted">
                    No documents submitted.
                  </p>
                ) : (
                  application.documents.map((doc) => (
                    <div
                      className="application-detail-document"
                      key={doc.id}
                    >
                      <div className="application-document-info">
                        <div className="application-document-icon">
                          <FileText size={23} />
                        </div>

                        <div>
                          <strong>{doc.document_name}</strong>
                          <p>{formatLabel(doc.document_type)}</p>
                          {doc.document_subject && (
                            <p>
                              Document Subject:{" "}
                              {formatLabel(doc.document_subject)}
                            </p>
                          )}
                          <p>Uploaded by: {doc.uploaded_by}</p>
                          <p>Uploaded: {formatDate(doc.created_at)}</p>
                          <p>Status: {doc.verification_status}</p>
                          <p>
                            Admin Remarks: {doc.admin_remarks || "None"}
                          </p>
                        </div>
                      </div>

                      <button
                        className="application-preview-button"
                        onClick={() => handleDocumentPreview(doc.id)}
                        disabled={documentLoadingId !== null}
                      >
                        {documentLoadingId === doc.id ? (
                          <>
                            <Loader2
                              size={16}
                              className="application-modal-spinner"
                            />
                            Opening...
                          </>
                        ) : (
                          <>
                            <ExternalLink size={16} />
                            View Document
                          </>
                        )}
                      </button>
                    </div>
                  ))
                )}
              </section>

              <section className="application-detail-section">
                <h3>Authorizations</h3>

                {application.authorizations.length === 0 ? (
                  <p className="application-detail-muted">
                    No authorization records found.
                  </p>
                ) : (
                  application.authorizations.map((record) => (
                    <div
                      className="application-detail-record"
                      key={record.id}
                    >
                      <div>
                        <label>Household</label>
                        <p>{record.household_number}</p>
                      </div>
                      <div>
                        <label>Homeowner</label>
                        <p>{record.homeowner_name}</p>
                      </div>
                      <div>
                        <label>Relationship</label>
                        <p>{record.relationship_to_homeowner}</p>
                      </div>
                      <div>
                        <label>Status</label>
                        <p>{record.authorization_status}</p>
                      </div>
                      <div>
                        <label>Admin Remarks</label>
                        <p>{record.admin_remarks || "None"}</p>
                      </div>
                    </div>
                  ))
                )}
              </section>

              {isPending ? (
                <section className="application-review-section">
                  <h3>Final Application Decision</h3>

                  <p>
                    Your decision will update the resident profile and
                    related verification records.
                  </p>

                  <label htmlFor="application-remarks">
                    Admin Remarks
                    <span className="application-optional">
                      {" "} (Required for rejection)
                    </span>
                  </label>

                  <textarea
                    id="application-remarks"
                    value={remarks}
                    onChange={(event) =>
                      setRemarks(event.target.value)
                    }
                    placeholder="Enter remarks or the reason for rejection..."
                    rows={4}
                    maxLength={2000}
                    disabled={decisionLoading}
                  />

                  <div className="application-review-actions">
                    <button
                      className="application-reject-button"
                      onClick={() => handleReview("REJECTED")}
                      disabled={decisionLoading}
                    >
                      {decisionLoading
                        ? "Processing..."
                        : "Reject Application"}
                    </button>

                    <button
                      className="application-approve-button"
                      onClick={() => handleReview("APPROVED")}
                      disabled={
                        decisionLoading ||
                        (Boolean(isRepresentative) &&
                          (!selectedHouseholdId ||
                            ownershipLoading ||
                            Boolean(ownershipError) ||
                            hasExistingOwner))
                      }
                    >
                      {decisionLoading ? (
                        <>
                          <Loader2
                            size={17}
                            className="application-modal-spinner"
                          />
                          Processing...
                        </>
                      ) : (
                        "Approve Application"
                      )}
                    </button>
                  </div>
                </section>
              ) : (
                <div className="application-reviewed-notice">
                  This application has already been reviewed. No further
                  decisions can be submitted.
                </div>
              )}
            </>
          ) : null}
        </div>
      </div>
    </div>
  );
}

export default ApplicationDetailModal;
