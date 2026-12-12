
import logging

from django.conf import settings
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status

from core.permissions import IsSuperAdmin

from core.models import (
    ResidentVerificationDocument,
    ResidentProfile,
    HouseholdOwnership,
    RepresentativeApplication,
)

from core.serializers.verification import (
    VerificationDocumentUploadSerializer,
    VerificationDocumentReviewSerializer,
    VerificationDocumentAdminListSerializer,
    ResidentVerificationDocumentListSerializer,
    ResidentVerificationAdminListSerializer,
    ResidentVerificationReviewSerializer,
    HouseholdOwnershipAdminListSerializer,
    HouseholdOwnershipReviewSerializer,
)

from core.services.supabase_storage import (
    upload_verification_document,
    get_supabase_client,
    generate_verification_document_url,
)


logger = logging.getLogger(__name__)


# ==========================================
# RESIDENT DOCUMENT UPLOAD
# ==========================================

class VerificationDocumentUploadView(APIView):

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):

        if not hasattr(request.user, "resident_profile"):
            return Response(
                {"error": "Resident profile not found."},
                status=status.HTTP_403_FORBIDDEN,
            )

        resident = request.user.resident_profile

        serializer = VerificationDocumentUploadSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data
        document_subject = data.get("document_subject")

        person = None
        representative_application = None

        # HOMEOWNER UPLOAD

        if resident.resident_type == "HOMEOWNER":

            person = resident.person

        # REPRESENTATIVE UPLOAD

        elif resident.resident_type == "REPRESENTATIVE":

            if resident.verification_status != "PENDING":
                return Response(
                    {
                        "error": (
                            "Documents can only be uploaded while "
                            "your verification is pending."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if document_subject not in [
                "REPRESENTATIVE",
                "HOMEOWNER",
            ]:
                return Response(
                    {
                        "error": (
                            "Please specify whether the document "
                            "belongs to the representative or "
                            "supports the homeowner's claim."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if document_subject == "REPRESENTATIVE":

                person = resident.person

            else:

                try:
                    representative_application = (
                        resident.representative_application
                    )

                except RepresentativeApplication.DoesNotExist:

                    return Response(
                        {
                            "error": "Representative application not found."
                        },
                        status=status.HTTP_404_NOT_FOUND,
                    )

                if (
                    representative_application.application_status
                    != "PENDING"
                ):
                    return Response(
                        {
                            "error": (
                                "Your representative application "
                                "is no longer pending."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

        else:

            return Response(
                {
                    "error": (
                        "Your resident type is not permitted "
                        "to upload verification documents."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # UPLOAD TO SUPABASE STORAGE

        file_path = None

        try:

            file_path = upload_verification_document(
                file=data["file"],
                resident_id=resident.id,
            )

            document = ResidentVerificationDocument.objects.create(
                person=person,
                uploaded_by=resident,
                representative_application=representative_application,
                document_type=data["document_type"],
                document_name=data["document_name"],
                file_path=file_path,
                verification_status="PENDING",
            )

            return Response(
                {
                    "message": "Verification document uploaded successfully.",
                    "document": {
                        "id": document.id,
                        "document_type": document.document_type,
                        "document_name": document.document_name,
                        "document_subject": document_subject,
                        "verification_status": document.verification_status,
                    },
                },
                status=status.HTTP_201_CREATED,
            )

        except Exception:

            logger.exception(
                "Verification document upload failed."
            )

            if file_path:

                try:
                    client = get_supabase_client()

                    client.storage.from_(
                        settings.SUPABASE_STORAGE_BUCKET
                    ).remove([file_path])

                except Exception:

                    logger.exception(
                        "Failed to clean up uploaded verification document."
                    )

            return Response(
                {
                    "error": "Unable to upload verification document."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ==========================================
# ADMIN DOCUMENT REVIEW
# ==========================================

class VerificationDocumentReviewView(APIView):

    permission_classes = [IsSuperAdmin]

    @transaction.atomic
    def patch(self, request, document_id):

        document = get_object_or_404(
            ResidentVerificationDocument.objects.select_for_update(),
            id=document_id,
        )

        if document.verification_status != "PENDING":
            return Response(
                {"error": "This document has already been reviewed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = VerificationDocumentReviewSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        document.verification_status = (
            serializer.validated_data["verification_status"]
        )

        document.admin_remarks = (
            serializer.validated_data.get("admin_remarks", "")
        )

        document.reviewed_at = timezone.now()

        document.save(
            update_fields=[
                "verification_status",
                "admin_remarks",
                "reviewed_at",
                "updated_at",
            ]
        )

        return Response(
            {
                "message": "Document reviewed successfully.",
                "document": {
                    "id": document.id,
                    "document_type": document.document_type,
                    "document_name": document.document_name,
                    "verification_status": document.verification_status,
                    "admin_remarks": document.admin_remarks,
                    "reviewed_at": document.reviewed_at,
                },
            },
            status=status.HTTP_200_OK,
        )


# ==========================================
# ADMIN PENDING DOCUMENT LIST
# ==========================================

class VerificationDocumentAdminListView(ListAPIView):

    permission_classes = [IsSuperAdmin]

    serializer_class = VerificationDocumentAdminListSerializer

    queryset = (
        ResidentVerificationDocument.objects
        .select_related(
            "person",
            "uploaded_by__person",
            "representative_application",
            "representative_application__representative__person",
        )
        .filter(verification_status="PENDING")
        .order_by("-created_at")
    )


# ==========================================
# RESIDENT DOCUMENT STATUS LIST
# ==========================================

class ResidentVerificationDocumentListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        if not hasattr(request.user, "resident_profile"):
            return Response(
                {"error": "Resident profile not found."},
                status=status.HTTP_403_FORBIDDEN,
            )

        resident = request.user.resident_profile

        documents = (
            ResidentVerificationDocument.objects
            .filter(uploaded_by=resident)
            .order_by("-created_at")
        )

        serializer = ResidentVerificationDocumentListSerializer(
            documents,
            many=True,
        )

        return Response(
            {
                "message": "Verification documents retrieved successfully.",
                "documents": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


# ==========================================
# ADMIN DOCUMENT PREVIEW
# ==========================================

class VerificationDocumentPreviewView(APIView):

    permission_classes = [IsSuperAdmin]

    def get(self, request, document_id):

        document = get_object_or_404(
            ResidentVerificationDocument,
            id=document_id,
        )

        try:

            signed_url = generate_verification_document_url(
                file_path=document.file_path,
                expires_in=300,
            )

            return Response(
                {
                    "message": "Document preview URL generated successfully.",
                    "document": {
                        "id": document.id,
                        "document_name": document.document_name,
                        "document_type": document.document_type,
                        "verification_status": document.verification_status,
                        "signed_url": signed_url,
                        "expires_in_seconds": 300,
                    },
                },
                status=status.HTTP_200_OK,
            )

        except Exception:

            logger.exception(
                "Failed to generate document preview URL. Document ID: %s",
                document.id,
            )

            return Response(
                {"error": "Unable to generate document preview URL."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ==========================================
# ADMIN PENDING RESIDENT VERIFICATION LIST
# ==========================================

class ResidentVerificationAdminListView(ListAPIView):

    permission_classes = [IsSuperAdmin]

    serializer_class = ResidentVerificationAdminListSerializer

    queryset = (
        ResidentProfile.objects
        .select_related("user", "person", "household")
        .filter(verification_status="PENDING")
        .order_by("-created_at")
    )


# ==========================================
# ADMIN RESIDENT VERIFICATION REVIEW
# ==========================================

class ResidentVerificationReviewView(APIView):

    permission_classes = [IsSuperAdmin]

    @transaction.atomic
    def patch(self, request, resident_id):

        resident = get_object_or_404(
            ResidentProfile.objects.select_for_update(),
            id=resident_id,
        )

        if resident.verification_status != "PENDING":
            return Response(
                {"error": "This resident has already been reviewed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ResidentVerificationReviewSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        resident.verification_status = (
            serializer.validated_data["verification_status"]
        )

        resident.admin_remarks = (
            serializer.validated_data.get("admin_remarks", "")
        )

        resident.save(
            update_fields=[
                "verification_status",
                "admin_remarks",
                "updated_at",
            ]
        )

        return Response(
            {
                "message": "Resident verification reviewed successfully.",
                "resident": {
                    "id": resident.id,
                    "person_name": resident.full_name,
                    "email": resident.user.email,
                    "resident_type": resident.resident_type,
                    "verification_status": resident.verification_status,
                    "admin_remarks": resident.admin_remarks,
                },
            },
            status=status.HTTP_200_OK,
        )


# ==========================================
# ADMIN PENDING HOUSEHOLD OWNERSHIP LIST
# ==========================================

class HouseholdOwnershipAdminListView(ListAPIView):

    permission_classes = [IsSuperAdmin]

    serializer_class = HouseholdOwnershipAdminListSerializer

    queryset = (
        HouseholdOwnership.objects
        .select_related("person", "household")
        .filter(verification_status="PENDING")
        .order_by("-created_at")
    )


# ==========================================
# ADMIN HOUSEHOLD OWNERSHIP REVIEW
# ==========================================

class HouseholdOwnershipReviewView(APIView):

    permission_classes = [IsSuperAdmin]

    @transaction.atomic
    def patch(self, request, ownership_id):

        # First retrieve the ownership record to identify its household.
        initial_ownership = get_object_or_404(
            HouseholdOwnership.objects.select_related("household"),
            id=ownership_id,
        )

        # Lock the household to prevent concurrent ownership changes.
        household = get_object_or_404(
            type(initial_ownership.household).objects.select_for_update(),
            id=initial_ownership.household_id,
        )

        # Lock the ownership record after locking its household.
        ownership = get_object_or_404(
            HouseholdOwnership.objects.select_for_update().select_related(
                "person",
                "household",
            ),
            id=ownership_id,
            household=household,
        )

        if ownership.verification_status != "PENDING":
            return Response(
                {
                    "error": "This ownership record has already been reviewed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = HouseholdOwnershipReviewSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        new_status = serializer.validated_data["verification_status"]

        # The system permits only one OWNER record per household.
        # The database constraint also enforces this rule.
        if ownership.ownership_type != "OWNER":
            return Response(
                {
                    "error": "Only OWNER records can be reviewed through this endpoint."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        ownership.verification_status = new_status

        ownership.admin_remarks = (
            serializer.validated_data.get("admin_remarks", "")
        )

        ownership.save(
            update_fields=[
                "verification_status",
                "admin_remarks",
                "updated_at",
            ]
        )

        return Response(
            {
                "message": "Household ownership reviewed successfully.",
                "ownership": {
                    "id": ownership.id,
                    "person_name": ownership.person.full_name,
                    "household_number": ownership.household.household_number,
                    "ownership_type": ownership.ownership_type,
                    "verification_status": ownership.verification_status,
                    "admin_remarks": ownership.admin_remarks,
                },
            },
            status=status.HTTP_200_OK,
        )
