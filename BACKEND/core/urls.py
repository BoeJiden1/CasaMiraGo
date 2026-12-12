
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from core.views.registration import RegistrationView
from core.views.login import LoginView
from core.views.admin_login import AdminLoginView
from core.views.profile import ResidentProfileView
from core.views.logout import LogoutView
from core.views.household import (
    HouseholdListView,
    AdminHouseholdOwnershipLookupView,
)
from core.views.dashboard import AdminDashboardStatsView

from core.views.verification import (
    VerificationDocumentUploadView,
    VerificationDocumentReviewView,
    VerificationDocumentAdminListView,
    ResidentVerificationDocumentListView,
    VerificationDocumentPreviewView,
    ResidentVerificationAdminListView,
    ResidentVerificationReviewView,
    HouseholdOwnershipAdminListView,
    HouseholdOwnershipReviewView,
)

from core.views.application import (
    AdminResidentApplicationDetailView,
    AdminResidentApplicationReviewView,
)


urlpatterns = [

    # ==========================================
    # AUTHENTICATION
    # ==========================================

    path("register/", RegistrationView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("admin/login/", AdminLoginView.as_view(), name="admin-login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),

    # ==========================================
    # RESIDENT PROFILE
    # ==========================================

    path("profile/", ResidentProfileView.as_view(), name="resident-profile"),

    # ==========================================
    # HOUSEHOLDS
    # ==========================================

    path("households/", HouseholdListView.as_view(), name="household-list"),

    # ==========================================
    # RESIDENT VERIFICATION DOCUMENTS
    # ==========================================

    path(
        "verification-documents/upload/",
        VerificationDocumentUploadView.as_view(),
        name="verification-document-upload",
    ),

    path(
        "verification-documents/my/",
        ResidentVerificationDocumentListView.as_view(),
        name="resident-verification-documents",
    ),

    # ==========================================
    # ADMIN RESIDENT APPLICATIONS
    # ==========================================

    path(
        "admin/residents/pending/",
        ResidentVerificationAdminListView.as_view(),
        name="admin-pending-residents",
    ),

    path(
        "admin/applications/<int:resident_id>/",
        AdminResidentApplicationDetailView.as_view(),
        name="admin-application-detail",
    ),

    path(
        "admin/applications/<int:resident_id>/review/",
        AdminResidentApplicationReviewView.as_view(),
        name="admin-application-review",
    ),

    # ==========================================
    # ADMIN HOUSEHOLD OWNERSHIP LOOKUP
    # ==========================================

    path(
        "admin/households/<int:household_id>/ownership/",
        AdminHouseholdOwnershipLookupView.as_view(),
        name="admin-household-ownership-lookup",
    ),

    # ==========================================
    # ADMIN VERIFICATION DOCUMENTS
    # ==========================================

    path(
        "admin/verification-documents/pending/",
        VerificationDocumentAdminListView.as_view(),
        name="admin-pending-verification-documents",
    ),

    path(
        "admin/verification-documents/<int:document_id>/review/",
        VerificationDocumentReviewView.as_view(),
        name="admin-verification-document-review",
    ),

    path(
        "admin/verification-documents/<int:document_id>/preview/",
        VerificationDocumentPreviewView.as_view(),
        name="admin-verification-document-preview",
    ),

    # ==========================================
    # ADMIN RESIDENT VERIFICATION
    # ==========================================

    path(
        "admin/residents/<int:resident_id>/review/",
        ResidentVerificationReviewView.as_view(),
        name="admin-resident-review",
    ),

    # ==========================================
    # ADMIN OWNERSHIP RECORDS
    # ==========================================

    path(
        "admin/ownerships/pending/",
        HouseholdOwnershipAdminListView.as_view(),
        name="admin-pending-ownerships",
    ),

    path(
        "admin/ownerships/<int:ownership_id>/review/",
        HouseholdOwnershipReviewView.as_view(),
        name="admin-ownership-review",
    ),

    # ==========================================
    # ADMIN DASHBOARD
    # ==========================================

    path(
        "admin/dashboard/stats/",
        AdminDashboardStatsView.as_view(),
        name="admin-dashboard-stats",
    ),

]
