
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from core.views.registration import RegistrationView
from core.views.login import LoginView
from core.views.admin_login import AdminLoginView
from core.views.profile import ResidentProfileView
from core.views.logout import LogoutView
from core.views.household import HouseholdListView

from core.views.verification import (
    VerificationDocumentUploadView,
    ResidentVerificationDocumentListView,
    VerificationDocumentPreviewView,
    ResidentVerificationAdminListView,
)

from core.views.application import (
    AdminResidentApplicationDetailView,
    AdminResidentApplicationReviewView,
)


urlpatterns = [

    # ==========================================
    # RESIDENT AUTHENTICATION
    # ==========================================

    path(
        "register/",
        RegistrationView.as_view(),
        name="resident-register",
    ),
    path(
        "login/",
        LoginView.as_view(),
        name="resident-login",
    ),
    path(
        "profile/",
        ResidentProfileView.as_view(),
        name="resident-profile",
    ),
    path(
        "logout/",
        LogoutView.as_view(),
        name="resident-logout",
    ),

    # ==========================================
    # ADMIN AUTHENTICATION
    # ==========================================

    path(
        "admin/login/",
        AdminLoginView.as_view(),
        name="admin-login",
    ),

    # ==========================================
    # TOKEN MANAGEMENT
    # ==========================================

    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh",
    ),

    # ==========================================
    # HOUSEHOLD
    # ==========================================

    path(
        "households/",
        HouseholdListView.as_view(),
        name="household-list",
    ),

    # ==========================================
    # RESIDENT DOCUMENT ENDPOINTS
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
    # ADMIN RESIDENT APPLICATION QUEUE
    # ==========================================

    path(
        "admin/residents/pending/",
        ResidentVerificationAdminListView.as_view(),
        name="admin-pending-residents",
    ),

    # ==========================================
    # ADMIN COMBINED APPLICATION REVIEW
    # ==========================================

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
    # ADMIN DOCUMENT PREVIEW
    # ==========================================

    path(
        "admin/verification-documents/<int:document_id>/preview/",
        VerificationDocumentPreviewView.as_view(),
        name="admin-verification-document-preview",
    ),
]
