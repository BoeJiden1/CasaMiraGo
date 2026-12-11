
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from rest_framework import status

from core.models import (
    ResidentProfile,
    ResidentVerificationDocument,
    HouseholdOwnership,
    HouseholdAuthorization,
)

from core.serializers.application import (
    AdminApplicationReviewSerializer,
)


# ==========================================
# ADMIN RESIDENT APPLICATION DETAIL
# ==========================================

class AdminResidentApplicationDetailView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request, resident_id):

        resident = get_object_or_404(
            ResidentProfile.objects.select_related(
                "user",
                "person",
                "household",
            ),
            id=resident_id,
        )

        # Household information
        household_data = None

        if resident.household:

            household = resident.household

            household_data = {
                "id": household.id,
                "household_number": household.household_number,
                "address": household.address,
                "phase": household.phase,
                "block": household.block,
                "lot": household.lot,
            }

        # Submitted documents
        documents = (
            ResidentVerificationDocument.objects
            .select_related("uploaded_by__person")
            .filter(person=resident.person)
            .order_by("-created_at")
        )

        documents_data = [
            {
                "id": document.id,
                "document_type": document.document_type,
                "document_name": document.document_name,
                "verification_status": document.verification_status,
                "admin_remarks": document.admin_remarks,
                "file_path": document.file_path,
                "uploaded_by": document.uploaded_by.full_name,
                "reviewed_at": document.reviewed_at,
                "created_at": document.created_at,
            }
            for document in documents
        ]

        # Household ownership
        ownerships = HouseholdOwnership.objects.none()

        if (
            resident.resident_type == "HOMEOWNER"
            and resident.household
        ):

            ownerships = (
                HouseholdOwnership.objects
                .select_related("person", "household")
                .filter(
                    person=resident.person,
                    household=resident.household,
                )
                .order_by("-created_at")
            )

        ownerships_data = [
            {
                "id": ownership.id,
                "household_number": ownership.household.household_number,
                "ownership_type": ownership.ownership_type,
                "verification_status": ownership.verification_status,
                "admin_remarks": ownership.admin_remarks,
                "created_at": ownership.created_at,
            }
            for ownership in ownerships
        ]

        # Representative authorization
        authorizations = (
            HouseholdAuthorization.objects
            .select_related("household", "homeowner")
            .filter(representative=resident)
            .order_by("-created_at")
        )

        authorizations_data = [
            {
                "id": authorization.id,
                "household_number": authorization.household.household_number,
                "homeowner_name": authorization.homeowner.full_name,
                "relationship_to_homeowner": (
                    authorization.relationship_to_homeowner
                ),
                "authorization_status": authorization.authorization_status,
                "admin_remarks": authorization.admin_remarks,
                "created_at": authorization.created_at,
            }
            for authorization in authorizations
        ]

        return Response(
            {
                "message": "Resident application retrieved successfully.",
                "application": {
                    "resident": {
                        "id": resident.id,
                        "person_id": resident.person.id,
                        "full_name": resident.full_name,
                        "email": resident.user.email,
                        "phone_number": resident.phone_number,
                        "resident_type": resident.resident_type,
                        "relationship_to_homeowner": (
                            resident.relationship_to_homeowner
                        ),
                        "verification_status": resident.verification_status,
                        "admin_remarks": resident.admin_remarks,
                        "created_at": resident.created_at,
                    },
                    "household": household_data,
                    "documents": documents_data,
                    "ownership_records": ownerships_data,
                    "authorizations": authorizations_data,
                }
            },
            status=status.HTTP_200_OK,
        )


# ==========================================
# ADMIN FINAL APPLICATION REVIEW
# ==========================================

class AdminResidentApplicationReviewView(APIView):

    permission_classes = [IsAdminUser]

    @transaction.atomic
    def patch(self, request, resident_id):

        # IMPORTANT:
        # Lock only the ResidentProfile table.
        # Do not use select_related() here because
        # household is a nullable foreign key.

        resident = get_object_or_404(
            ResidentProfile.objects.select_for_update(),
            id=resident_id,
        )

        # Prevent duplicate reviews
        if resident.verification_status != "PENDING":

            return Response(
                {
                    "error": "This application has already been reviewed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Validate administrator decision
        serializer = AdminApplicationReviewSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        decision = serializer.validated_data["verification_status"]

        remarks = serializer.validated_data.get(
            "admin_remarks",
            "",
        )

        # ==========================================
        # LOCK RELATED RECORDS
        # ==========================================

        documents = list(
            ResidentVerificationDocument.objects
            .select_for_update()
            .filter(person=resident.person)
        )

        ownerships = []

        if resident.resident_type == "HOMEOWNER":

            ownerships = list(
                HouseholdOwnership.objects
                .select_for_update()
                .filter(
                    person=resident.person,
                    household_id=resident.household_id,
                )
            )

        authorizations = []

        if resident.resident_type == "REPRESENTATIVE":

            authorizations = list(
                HouseholdAuthorization.objects
                .select_for_update()
                .filter(representative=resident)
            )

        # ==========================================
        # VALIDATE APPROVAL REQUIREMENTS
        # ==========================================

        if decision == "APPROVED":

            if not documents:

                return Response(
                    {
                        "error": (
                            "Cannot approve an application without "
                            "verification documents."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if resident.resident_type == "HOMEOWNER":

                if not resident.household_id:

                    return Response(
                        {
                            "error": (
                                "Homeowner application has no assigned household."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                if not ownerships:

                    return Response(
                        {
                            "error": (
                                "No household ownership record was found "
                                "for this homeowner."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            if resident.resident_type == "REPRESENTATIVE":

                if not authorizations:

                    return Response(
                        {
                            "error": (
                                "No representative authorization record "
                                "was found."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

        # ==========================================
        # UPDATE RESIDENT PROFILE
        # ==========================================

        resident.verification_status = decision
        resident.admin_remarks = remarks

        resident.save(
            update_fields=[
                "verification_status",
                "admin_remarks",
                "updated_at",
            ]
        )

        # ==========================================
        # UPDATE ALL SUBMITTED DOCUMENTS
        # ==========================================

        reviewed_at = timezone.now()

        for document in documents:

            document.verification_status = decision
            document.admin_remarks = remarks
            document.reviewed_at = reviewed_at

            document.save(
                update_fields=[
                    "verification_status",
                    "admin_remarks",
                    "reviewed_at",
                    "updated_at",
                ]
            )

        # ==========================================
        # UPDATE HOUSEHOLD OWNERSHIP
        # ==========================================

        for ownership in ownerships:

            ownership.verification_status = decision
            ownership.admin_remarks = remarks

            ownership.save(
                update_fields=[
                    "verification_status",
                    "admin_remarks",
                    "updated_at",
                ]
            )

        # ==========================================
        # UPDATE REPRESENTATIVE AUTHORIZATION
        # ==========================================

        for authorization in authorizations:

            authorization.authorization_status = decision
            authorization.admin_remarks = remarks

            authorization.save(
                update_fields=[
                    "authorization_status",
                    "admin_remarks",
                    "updated_at",
                ]
            )

        # ==========================================
        # FINAL RESPONSE
        # ==========================================

        return Response(
            {
                "message": "Resident application reviewed successfully.",
                "application": {
                    "resident_id": resident.id,
                    "person_name": resident.full_name,
                    "resident_type": resident.resident_type,
                    "household_number": (
                        resident.household.household_number
                        if resident.household
                        else None
                    ),
                    "final_decision": decision,
                    "admin_remarks": remarks,
                    "updated_records": {
                        "resident_profile": 1,
                        "documents": len(documents),
                        "ownership_records": len(ownerships),
                        "authorization_records": len(authorizations),
                    },
                }
            },
            status=status.HTTP_200_OK,
        )
