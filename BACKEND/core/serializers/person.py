
from rest_framework import serializers
from core.models import Person


class PersonSerializer(serializers.ModelSerializer):

    class Meta:
        model = Person

        fields = [
            "id",
            "first_name",
            "middle_name",
            "last_name",
            "suffix",
            "date_of_birth",
            "gender",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]
