
from rest_framework import serializers
from core.models import Household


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
