
from pathlib import Path

from rest_framework import serializers

from core.models import (
    ResidentVerificationDocument,
    ResidentProfile,
    HouseholdOwnership,
)


# ==========================================
# RESIDENT DOCUMENT UPLOAD
# ==========================================

class VerificationDocumentUploadSerializer(serializers.Serializer):

    DOCUMENT_SUBJECT_CHOICES = [
        ("REPRESENTATIVE", "Representative"),
        ("HOMEOWNER", "Homeowner"),
    ]

    document_type = serializers.ChoiceField(
        choices=ResidentVerificationDocument.DOCUMENT_TYPES
    )

    document_subject = serializers.ChoiceField(
        choices=DOCUMENT_SUBJECT_CHOICES,
        required=False,
    )

    document_name = serializers.CharField(max_length=150)

    file = serializers.FileField()

    def validate_file(self, value):

        allowed_extensions = [".jpg", ".jpeg", ".png", ".pdf"]

        allowed_content_types = [
            "image/jpeg",
            "image/png",
            "application/pdf",
        ]

        extension = Path(value.name).suffix.lower()

        if extension not in allowed_extensions:
            raise serializers.ValidationError(
                "Only JPG, JPEG, PNG, and PDF files are allowed."
            )

        if value.content_type not in allowed_content_types:
            raise serializers.ValidationError("Invalid file type.")

        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError(
                "File size must not exceed 10 MB."
            )

        return value

    def validate_document_name(self, value):
        return value.strip().upper()

    def validate(self, attrs):

        document_subject = attrs.get("document_subject")
        document_type = attrs["document_type"]

        allowed_homeowner_documents = [
            "GOVERNMENT_ID",
            "PROOF_OF_OWNERSHIP",
            "UTILITY_BILL",
            "OTHER",
        ]

        if (
            document_subject == "HOMEOWNER"
            and document_type not in allowed_homeowner_documents
        ):
            raise serializers.ValidationError({
                "document_type": (
                    "This document type is not allowed for homeowner evidence."
                )
            })

        return attrs


# ==========================================
# ADMIN DOCUMENT REVIEW
# ==========================================

class VerificationDocumentReviewSerializer(serializers.Serializer):

    verification_status = serializers.ChoiceField(
        choices=[
            ("APPROVED", "Approved"),
            ("REJECTED", "Rejected"),
        ]
    )

    admin_remarks = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=2000,
    )

    def validate(self, attrs):

        if (
            attrs["verification_status"] == "REJECTED"
            and not attrs.get("admin_remarks", "").strip()
        ):
            raise serializers.ValidationError({
                "admin_remarks": (
                    "Please provide a reason for rejecting this document."
                )
            })

        return attrs

    def validate_admin_remarks(self, value):
        return value.strip()


# ==========================================
# ADMIN DOCUMENT LIST
# ==========================================

class VerificationDocumentAdminListSerializer(
    serializers.ModelSerializer
):

    person_name = serializers.SerializerMethodField()

    uploaded_by_name = serializers.CharField(
        source="uploaded_by.full_name",
        read_only=True,
    )

    representative_application_id = serializers.SerializerMethodField()

    document_subject = serializers.SerializerMethodField()

    class Meta:

        model = ResidentVerificationDocument

        fields = [
            "id",
            "person_name",
            "uploaded_by_name",
            "representative_application_id",
            "document_subject",
            "document_type",
            "document_name",
            "file_path",
            "verification_status",
            "admin_remarks",
            "reviewed_at",
            "created_at",
        ]

        read_only_fields = fields

    def get_person_name(self, obj):

        if obj.person:
            return obj.person.full_name

        if obj.representative_application:
            application = obj.representative_application

            return (
                application.homeowner_first_name
                + " "
                + application.homeowner_last_name
            )

        return None

    def get_representative_application_id(self, obj):

        if obj.representative_application:
            return obj.representative_application.id

        return None

    def get_document_subject(self, obj):

        if obj.representative_application_id:
            return "HOMEOWNER"

        if obj.person:
            if obj.uploaded_by.resident_type == "REPRESENTATIVE":
                return "REPRESENTATIVE"

            return "RESIDENT"

        return "UNKNOWN"


# ==========================================
# RESIDENT DOCUMENT STATUS LIST
# ==========================================

class ResidentVerificationDocumentListSerializer(
    serializers.ModelSerializer
):

    document_subject = serializers.SerializerMethodField()

    class Meta:

        model = ResidentVerificationDocument

        fields = [
            "id",
            "document_type",
            "document_name",
            "document_subject",
            "verification_status",
            "admin_remarks",
            "reviewed_at",
            "created_at",
        ]

        read_only_fields = fields

    def get_document_subject(self, obj):

        if obj.representative_application_id:
            return "HOMEOWNER"

        if obj.person:
            if obj.uploaded_by.resident_type == "REPRESENTATIVE":
                return "REPRESENTATIVE"

            return "RESIDENT"

        return "UNKNOWN"


# ==========================================
# ADMIN RESIDENT VERIFICATION LIST
# ==========================================

class ResidentVerificationAdminListSerializer(
    serializers.ModelSerializer
):

    person_name = serializers.CharField(
        source="person.full_name",
        read_only=True,
    )

    email = serializers.EmailField(
        source="user.email",
        read_only=True,
    )

    household_number = serializers.SerializerMethodField()

    class Meta:

        model = ResidentProfile

        fields = [
            "id",
            "person_name",
            "email",
            "phone_number",
            "resident_type",
            "relationship_to_homeowner",
            "household_number",
            "verification_status",
            "admin_remarks",
            "created_at",
        ]

        read_only_fields = fields

    def get_household_number(self, obj):

        if obj.household:
            return obj.household.household_number

        return None


# ==========================================
# ADMIN RESIDENT VERIFICATION REVIEW
# ==========================================

class ResidentVerificationReviewSerializer(serializers.Serializer):

    verification_status = serializers.ChoiceField(
        choices=[
            ("APPROVED", "Approved"),
            ("REJECTED", "Rejected"),
        ]
    )

    admin_remarks = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=2000,
    )

    def validate(self, attrs):

        if (
            attrs["verification_status"] == "REJECTED"
            and not attrs.get("admin_remarks", "").strip()
        ):
            raise serializers.ValidationError({
                "admin_remarks": (
                    "Please provide a reason for rejecting this resident."
                )
            })

        return attrs

    def validate_admin_remarks(self, value):
        return value.strip()


# ==========================================
# ADMIN HOUSEHOLD OWNERSHIP LIST
# ==========================================

class HouseholdOwnershipAdminListSerializer(
    serializers.ModelSerializer
):

    person_name = serializers.CharField(
        source="person.full_name",
        read_only=True,
    )

    household_number = serializers.CharField(
        source="household.household_number",
        read_only=True,
    )

    class Meta:

        model = HouseholdOwnership

        fields = [
            "id",
            "person_name",
            "household_number",
            "ownership_type",
            "verification_status",
            "admin_remarks",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields


# ==========================================
# ADMIN HOUSEHOLD OWNERSHIP REVIEW
# ==========================================

class HouseholdOwnershipReviewSerializer(serializers.Serializer):

    verification_status = serializers.ChoiceField(
        choices=[
            ("APPROVED", "Approved"),
            ("REJECTED", "Rejected"),
        ]
    )

    admin_remarks = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=2000,
    )

    def validate(self, attrs):

        if (
            attrs["verification_status"] == "REJECTED"
            and not attrs.get("admin_remarks", "").strip()
        ):
            raise serializers.ValidationError({
                "admin_remarks": (
                    "Please provide a reason for rejecting this ownership record."
                )
            })

        return attrs

    def validate_admin_remarks(self, value):
        return value.strip()
