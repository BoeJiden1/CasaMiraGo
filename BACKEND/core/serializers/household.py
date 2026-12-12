
from rest_framework import serializers

from core.models import Household, HouseholdOwnership


class HouseholdSerializer(serializers.ModelSerializer):
    class Meta:
        model = Household
        fields = [
            "id",
            "household_number",
            "phase",
            "block",
            "lot",
        ]
        read_only_fields = fields


class HouseholdOwnershipLookupSerializer(serializers.ModelSerializer):
    person_name = serializers.CharField(
        source="person.full_name",
        read_only=True,
    )

    person_id = serializers.IntegerField(
        source="person.id",
        read_only=True,
    )

    resident_account_exists = serializers.SerializerMethodField()
    resident_id = serializers.SerializerMethodField()
    resident_email = serializers.SerializerMethodField()

    class Meta:
        model = HouseholdOwnership
        fields = [
            "id",
            "person_id",
            "person_name",
            "ownership_type",
            "verification_status",
            "admin_remarks",
            "resident_account_exists",
            "resident_id",
            "resident_email",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_resident_account_exists(self, obj):
        return hasattr(obj.person, "resident_profile")

    def get_resident_id(self, obj):
        resident = getattr(obj.person, "resident_profile", None)
        return resident.id if resident else None

    def get_resident_email(self, obj):
        resident = getattr(obj.person, "resident_profile", None)
        return resident.user.email if resident else None


class HouseholdOwnershipLookupResponseSerializer(serializers.ModelSerializer):
    ownership_records = HouseholdOwnershipLookupSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Household
        fields = [
            "id",
            "household_number",
            "phase",
            "block",
            "lot",
            "ownership_records",
        ]
        read_only_fields = fields
