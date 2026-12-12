
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from core.permissions import IsSuperAdmin

from core.models import (
    Person,
    Household,
    ResidentProfile,
    ResidentVerificationDocument,
    HouseholdOwnership,
    HouseholdAuthorization,
    RepresentativeApplication,
)

from core.serializers.application import (
    AdminApplicationReviewSerializer,
)


# ==========================================
# ADMIN RESIDENT APPLICATION DETAIL
# ==========================================

class AdminResidentApplicationDetailView(APIView):

    permission_classes = [IsSuperAdmin]

    def get(self, request, resident_id):

        resident = get_object_or_404(
            ResidentProfile.objects.select_related(
                "user",
                "person",
                "household",
            ),
            id=resident_id,
        )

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

        representative_application = None
        representative_application_data = None

        if resident.resident_type == "REPRESENTATIVE":

            representative_application = get_object_or_404(
                RepresentativeApplication.objects.select_related(
                    "verified_homeowner",
                    "verified_household",
                ),
                representative=resident,
            )

            representative_application_data = {
                "id": representative_application.id,
                "application_status": (
                    representative_application.application_status
                ),
                "homeowner_claim": {
                    "first_name": representative_application.homeowner_first_name,
                    "middle_name": representative_application.homeowner_middle_name,
                    "last_name": representative_application.homeowner_last_name,
                    "suffix": representative_application.homeowner_suffix,
                    "date_of_birth": representative_application.homeowner_date_of_birth,
                    "gender": representative_application.homeowner_gender,
                    "phone_number": representative_application.homeowner_phone_number,
                    "relationship_to_homeowner": (
                        representative_application.relationship_to_homeowner
                    ),
                },
                "verified_homeowner": (
                    {
                        "id": representative_application.verified_homeowner.id,
                        "full_name": (
                            representative_application.verified_homeowner.full_name
                        ),
                    }
                    if representative_application.verified_homeowner
                    else None
                ),
                "verified_household": (
                    {
                        "id": representative_application.verified_household.id,
                        "household_number": (
                            representative_application.verified_household.household_number
                        ),
                    }
                    if representative_application.verified_household
                    else None
                ),
                "admin_remarks": representative_application.admin_remarks,
                "created_at": representative_application.created_at,
            }

        # ======================================
        # VERIFICATION DOCUMENTS
        # ======================================

        document_filters = Q(person=resident.person)

        if representative_application:
            document_filters |= Q(
                representative_application=representative_application
            )

        documents = (
            ResidentVerificationDocument.objects
            .select_related(
                "person",
                "uploaded_by__person",
                "representative_application",
            )
            .filter(document_filters)
            .order_by("-created_at")
        )

        documents_data = []

        for document in documents:

            if (
                representative_application
                and document.representative_application_id
                == representative_application.id
            ):
                document_subject = "HOMEOWNER"

            elif document.person_id == resident.person_id:
                document_subject = (
                    "REPRESENTATIVE"
                    if resident.resident_type == "REPRESENTATIVE"
                    else "RESIDENT"
                )

            else:
                document_subject = "UNKNOWN"

            documents_data.append({
                "id": document.id,
                "document_type": document.document_type,
                "document_name": document.document_name,
                "document_subject": document_subject,
                "verification_status": document.verification_status,
                "admin_remarks": document.admin_remarks,
                "file_path": document.file_path,
                "uploaded_by": document.uploaded_by.full_name,
                "reviewed_at": document.reviewed_at,
                "created_at": document.created_at,
            })

        # ======================================
        # OWNERSHIP RECORDS
        # ======================================

        ownerships = HouseholdOwnership.objects.none()

        if resident.resident_type == "HOMEOWNER" and resident.household:

            ownerships = (
                HouseholdOwnership.objects
                .select_related("person", "household")
                .filter(
                    person=resident.person,
                    household=resident.household,
                )
            )

        if (
            representative_application
            and representative_application.verified_homeowner_id
            and representative_application.verified_household_id
        ):

            ownerships = (
                HouseholdOwnership.objects
                .select_related("person", "household")
                .filter(
                    person=representative_application.verified_homeowner,
                    household=representative_application.verified_household,
                )
            )

        ownerships_data = [
            {
                "id": ownership.id,
                "person_name": ownership.person.full_name,
                "household_number": ownership.household.household_number,
                "ownership_type": ownership.ownership_type,
                "verification_status": ownership.verification_status,
                "admin_remarks": ownership.admin_remarks,
                "created_at": ownership.created_at,
            }
            for ownership in ownerships
        ]

        # ======================================
        # HOUSEHOLD AUTHORIZATIONS
        # ======================================

        authorizations = (
            HouseholdAuthorization.objects
            .select_related("household", "homeowner")
            .filter(representative=resident)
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

        # ======================================
        # RESPONSE
        # ======================================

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
                    "representative_application": (
                        representative_application_data
                    ),
                }
            },
            status=status.HTTP_200_OK,
        )


# ==========================================
# ADMIN FINAL APPLICATION REVIEW
# ==========================================

class AdminResidentApplicationReviewView(APIView):

    permission_classes = [IsSuperAdmin]

    @transaction.atomic
    def patch(self, request, resident_id):

        # ======================================
        # LOCK RESIDENT
        # ======================================

        resident = get_object_or_404(
            ResidentProfile.objects
            .select_related("person", "household", "user")
            .select_for_update(of=("self",)),
            id=resident_id,
        )

        if resident.verification_status != "PENDING":
            return Response(
                {
                    "error": "This application has already been reviewed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ======================================
        # VALIDATE REQUEST
        # ======================================

        serializer = AdminApplicationReviewSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data

        decision = data["verification_status"]
        remarks = data.get("admin_remarks", "")

        # ======================================
        # LOCK REPRESENTATIVE APPLICATION
        # ======================================

        representative_application = None

        if resident.resident_type == "REPRESENTATIVE":

            representative_application = get_object_or_404(
                RepresentativeApplication.objects.select_for_update(),
                representative=resident,
            )

            if representative_application.application_status != "PENDING":
                return Response(
                    {
                        "error": (
                            "This representative application "
                            "has already been reviewed."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # ======================================
        # GET RELATED DOCUMENTS
        # ======================================

        document_filters = Q(person=resident.person)

        if representative_application:
            document_filters |= Q(
                representative_application=representative_application
            )

        documents = list(
            ResidentVerificationDocument.objects
            .select_for_update()
            .filter(document_filters)
        )

        if decision == "APPROVED" and not documents:
            return Response(
                {
                    "error": (
                        "Cannot approve an application without "
                        "verification documents."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ======================================
        # PREPARE HOMEOWNER APPROVAL
        # ======================================

        ownerships = []

        if resident.resident_type == "HOMEOWNER" and decision == "APPROVED":

            if not resident.household_id:
                return Response(
                    {
                        "error": "Homeowner has no assigned household."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            household = get_object_or_404(
                Household.objects.select_for_update(),
                id=resident.household_id,
            )

            ownerships = list(
                HouseholdOwnership.objects
                .select_for_update()
                .filter(
                    household=household,
                    ownership_type="OWNER",
                )
            )

            matching_ownership = [
                record for record in ownerships
                if record.person_id == resident.person_id
            ]

            if not matching_ownership:
                return Response(
                    {
                        "error": (
                            "No ownership record belonging to this "
                            "resident was found for the household."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if any(
                record.verification_status == "REJECTED"
                for record in matching_ownership
            ):
                return Response(
                    {
                        "error": (
                            "This homeowner's ownership record has been rejected. "
                            "Resolve the ownership record before approving the application."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if any(
                record.person_id != resident.person_id
                for record in ownerships
            ):
                return Response(
                    {
                        "error": (
                            "This household already has another "
                            "registered owner."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # ======================================
        # PREPARE REPRESENTATIVE APPROVAL
        # ======================================

        household = None
        homeowner = None
        ownership = None
        homeowner_will_be_created = False

        if (
            resident.resident_type == "REPRESENTATIVE"
            and decision == "APPROVED"
        ):

            homeowner_id = data.get("verified_homeowner_id")
            household_id = data.get("verified_household_id")

            if not household_id:
                return Response(
                    {
                        "error": "A verified household must be selected."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            household = get_object_or_404(
                Household.objects.select_for_update(),
                id=household_id,
            )

            # ==================================
            # FIND EXISTING HOMEOWNER
            # ==================================

            if homeowner_id:

                homeowner = get_object_or_404(
                    Person.objects.select_for_update(),
                    id=homeowner_id,
                )

                claimed = representative_application

                same_identity = (
                    homeowner.first_name.strip().upper()
                    == claimed.homeowner_first_name.strip().upper()

                    and homeowner.last_name.strip().upper()
                    == claimed.homeowner_last_name.strip().upper()
                )

                if claimed.homeowner_middle_name:
                    same_identity = (
                        same_identity
                        and (
                            (homeowner.middle_name or "").strip().upper()
                            == claimed.homeowner_middle_name.strip().upper()
                        )
                    )

                if claimed.homeowner_suffix:
                    same_identity = (
                        same_identity
                        and (
                            (homeowner.suffix or "").strip().upper()
                            == claimed.homeowner_suffix.strip().upper()
                        )
                    )

                if claimed.homeowner_date_of_birth:
                    same_identity = (
                        same_identity
                        and homeowner.date_of_birth
                        == claimed.homeowner_date_of_birth
                    )

                if claimed.homeowner_gender:
                    same_identity = (
                        same_identity
                        and homeowner.gender
                        == claimed.homeowner_gender
                    )

                if not same_identity:
                    return Response(
                        {
                            "error": (
                                "The selected homeowner does not match "
                                "the claimed homeowner information."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            else:
                homeowner_will_be_created = True

            # ==================================
            # CHECK THE HOUSEHOLD'S EXISTING OWNER
            # ==================================

            existing_owners = list(
                HouseholdOwnership.objects
                .select_for_update()
                .select_related("person")
                .filter(
                    household=household,
                    ownership_type="OWNER",
                )
            )

            if homeowner:

                conflicting_owner = next(
                    (
                        record
                        for record in existing_owners
                        if record.person_id != homeowner.id
                    ),
                    None,
                )

                if conflicting_owner:
                    return Response(
                        {
                            "error": (
                                "This household already has an owner: "
                                f"{conflicting_owner.person.full_name}. "
                                "A second owner cannot be assigned."
                            ),
                            "existing_owner": {
                                "person_id": conflicting_owner.person_id,
                                "person_name": conflicting_owner.person.full_name,
                                "verification_status": (
                                    conflicting_owner.verification_status
                                ),
                            },
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                ownership = next(
                    (
                        record
                        for record in existing_owners
                        if record.person_id == homeowner.id
                    ),
                    None,
                )

                if ownership and ownership.verification_status == "REJECTED":
                    return Response(
                        {
                            "error": (
                                "This homeowner's ownership record "
                                "is currently rejected."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            elif existing_owners:

                existing_owner = existing_owners[0]

                return Response(
                    {
                        "error": (
                            "This household already has a registered owner. "
                            "You cannot create another owner for it."
                        ),
                        "existing_owner": {
                            "person_id": existing_owner.person_id,
                            "person_name": existing_owner.person.full_name,
                            "verification_status": (
                                existing_owner.verification_status
                            ),
                        },
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # ==================================
            # CHECK EXISTING AUTHORIZATION
            # ==================================

            existing_authorization = (
                HouseholdAuthorization.objects
                .select_for_update()
                .filter(representative=resident)
                .first()
            )

            if existing_authorization:
                return Response(
                    {
                        "error": (
                            "An authorization record already exists "
                            "for this representative."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # ======================================
        # CREATE OR LINK HOMEOWNER
        # ======================================

        authorization_created = False
        ownership_created = False

        if (
            resident.resident_type == "REPRESENTATIVE"
            and decision == "APPROVED"
        ):

            if homeowner_will_be_created:

                homeowner = Person.objects.create(
                    first_name=representative_application.homeowner_first_name,
                    middle_name=representative_application.homeowner_middle_name or None,
                    last_name=representative_application.homeowner_last_name,
                    suffix=representative_application.homeowner_suffix or None,
                    date_of_birth=representative_application.homeowner_date_of_birth,
                    gender=representative_application.homeowner_gender,
                )

            # ==================================
            # CREATE OR UPDATE THE SOLE OWNER
            # ==================================

            if ownership:

                ownership.verification_status = "APPROVED"
                ownership.admin_remarks = (
                    "Verified manually by Superadmin "
                    "against physical subdivision records."
                )

                ownership.save(
                    update_fields=[
                        "verification_status",
                        "admin_remarks",
                        "updated_at",
                    ]
                )

            else:

                ownership = HouseholdOwnership.objects.create(
                    household=household,
                    person=homeowner,
                    ownership_type="OWNER",
                    verification_status="APPROVED",
                    admin_remarks=(
                        "Verified manually by Superadmin "
                        "against physical subdivision records."
                    ),
                )

                ownership_created = True

            # ==================================
            # CREATE HOUSEHOLD AUTHORIZATION
            # ==================================

            HouseholdAuthorization.objects.create(
                household=household,
                representative=resident,
                homeowner=homeowner,
                relationship_to_homeowner=(
                    representative_application.relationship_to_homeowner
                ),
                authorization_status="APPROVED",
                admin_remarks=(
                    "Approved after manual verification "
                    "against physical subdivision records."
                ),
            )

            authorization_created = True

            # ==================================
            # LINK REPRESENTATIVE TO HOUSEHOLD
            # ==================================

            resident.household = household

            # ==================================
            # UPDATE REPRESENTATIVE APPLICATION
            # ==================================

            representative_application.verified_homeowner = homeowner
            representative_application.verified_household = household
            representative_application.application_status = "APPROVED"
            representative_application.admin_remarks = remarks

            representative_application.save(
                update_fields=[
                    "verified_homeowner",
                    "verified_household",
                    "application_status",
                    "admin_remarks",
                    "updated_at",
                ]
            )

        # ======================================
        # REJECT REPRESENTATIVE APPLICATION
        # ======================================

        elif (
            resident.resident_type == "REPRESENTATIVE"
            and decision == "REJECTED"
        ):

            representative_application.application_status = "REJECTED"
            representative_application.admin_remarks = remarks

            representative_application.save(
                update_fields=[
                    "application_status",
                    "admin_remarks",
                    "updated_at",
                ]
            )

        # ======================================
        # UPDATE RESIDENT PROFILE
        # ======================================

        resident.verification_status = decision
        resident.admin_remarks = remarks

        resident.save(
            update_fields=[
                "household",
                "verification_status",
                "admin_remarks",
                "updated_at",
            ]
        )

        # ======================================
        # UPDATE DOCUMENTS
        # ======================================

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

        # ======================================
        # UPDATE HOMEOWNER OWNERSHIP
        # ======================================

        if resident.resident_type == "HOMEOWNER":

            for ownership_record in ownerships:

                ownership_record.verification_status = decision
                ownership_record.admin_remarks = remarks

                ownership_record.save(
                    update_fields=[
                        "verification_status",
                        "admin_remarks",
                        "updated_at",
                    ]
                )

        # ======================================
        # RESPONSE
        # ======================================

        updated_ownership_count = len(ownerships)

        if ownership_created:
            updated_ownership_count += 1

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
                        "ownership_records": updated_ownership_count,
                        "authorization_records": (
                            1 if authorization_created else 0
                        ),
                    },
                },
            },
            status=status.HTTP_200_OK,
        )
