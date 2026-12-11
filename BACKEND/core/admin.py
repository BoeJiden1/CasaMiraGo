
from django.contrib import admin
from .models import (
    Person,
    ResidentProfile,
    Household,
    HouseholdAuthorization,
    HouseholdOwnership,
    ResidentVerificationDocument,
)


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "full_name",
        "date_of_birth",
        "gender",
        "created_at",
    )

    search_fields = (
        "first_name",
        "middle_name",
        "last_name",
    )


@admin.register(ResidentProfile)
class ResidentProfileAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "full_name",
        "user",
        "household",
        "resident_type",
        "verification_status",
    )

    search_fields = (
        "person__first_name",
        "person__middle_name",
        "person__last_name",
        "user__email",
        "phone_number",
    )

    list_filter = (
        "resident_type",
        "verification_status",
    )


@admin.register(Household)
class HouseholdAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "household_number",
        "phase",
        "block",
        "lot",
        "created_at",
    )

    search_fields = (
        "household_number",
        "address",
        "phase",
        "block",
        "lot",
    )

    list_filter = (
        "phase",
        "block",
    )



@admin.register(HouseholdOwnership)
class HouseholdOwnershipAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "household",
        "person",
        "ownership_type",
        "verification_status",
    )

    search_fields = (
        "person__first_name",
        "person__last_name",
        "household__household_number",
    )

    list_filter = (
        "ownership_type",
        "verification_status",
    )


@admin.register(HouseholdAuthorization)
class HouseholdAuthorizationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "household",
        "representative",
        "homeowner",
        "authorization_status",
    )

    search_fields = (
        "representative__person__first_name",
        "representative__person__last_name",
        "homeowner__first_name",
        "homeowner__last_name",
    )

    list_filter = (
        "authorization_status",
    )


@admin.register(ResidentVerificationDocument)
class ResidentVerificationDocumentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "person",
        "uploaded_by",
        "document_type",
        "verification_status",
        "created_at",
    )

    search_fields = (
        "person__first_name",
        "person__last_name",
        "document_name",
    )

    list_filter = (
        "document_type",
        "verification_status",
    )
