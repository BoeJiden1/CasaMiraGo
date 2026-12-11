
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

    document_type = serializers.ChoiceField(
        choices=ResidentVerificationDocument.DOCUMENT_TYPES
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

    person_name = serializers.CharField(
        source="person.full_name",
        read_only=True,
    )

    uploaded_by_name = serializers.CharField(
        source="uploaded_by.full_name",
        read_only=True,
    )

    class Meta:

        model = ResidentVerificationDocument

        fields = [
            "id",
            "person_name",
            "uploaded_by_name",
            "document_type",
            "document_name",
            "file_path",
            "verification_status",
            "admin_remarks",
            "reviewed_at",
            "created_at",
        ]

        read_only_fields = fields


# ==========================================
# RESIDENT DOCUMENT STATUS LIST
# ==========================================

class ResidentVerificationDocumentListSerializer(
    serializers.ModelSerializer
):

    class Meta:

        model = ResidentVerificationDocument

        fields = [
            "id",
            "document_type",
            "document_name",
            "verification_status",
            "admin_remarks",
            "reviewed_at",
            "created_at",
        ]

        read_only_fields = fields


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
