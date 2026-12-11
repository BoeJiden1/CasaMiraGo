
from rest_framework import serializers
from core.models import ResidentProfile
from .person import PersonSerializer


class ResidentProfileSerializer(serializers.ModelSerializer):

    person_details = PersonSerializer(
        source="person",
        read_only=True
    )

    class Meta:
        model = ResidentProfile

        fields = [
            "id",
            "user",
            "person",
            "person_details",
            "phone_number",
            "household",
            "resident_type",
            "relationship_to_homeowner",
            "verification_status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "person_details",
            "household",
            "verification_status",
            "created_at",
            "updated_at",
        ]
