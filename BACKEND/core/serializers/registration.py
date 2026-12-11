
from rest_framework import serializers
from django.contrib.auth.models import User
from datetime import date

from core.models import Person, ResidentProfile, Household


class RegistrationSerializer(serializers.Serializer):

    # Personal information
    first_name = serializers.CharField(max_length=100)
    middle_name = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True
    )
    last_name = serializers.CharField(max_length=100)
    suffix = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True
    )

    date_of_birth = serializers.DateField()

    gender = serializers.ChoiceField(
        choices=Person.GENDER_CHOICES
    )

    # Account information
    email = serializers.EmailField()
    phone_number = serializers.CharField(max_length=20)

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )
    confirm_password = serializers.CharField(
        write_only=True
    )

    # Household selection
    household = serializers.PrimaryKeyRelatedField(
        queryset=Household.objects.all()
    )

    def validate_email(self, value):
        value = value.lower()

        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return value

    def validate_date_of_birth(self, value):
        if value >= date.today():
            raise serializers.ValidationError(
                "Date of birth must be in the past."
            )

        return value

    def validate(self, attrs):

        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        # Normalize personal information
        uppercase_fields = [
            "first_name",
            "middle_name",
            "last_name",
            "suffix",
        ]

        for field in uppercase_fields:
            if attrs.get(field):
                attrs[field] = attrs[field].strip().upper()

        return attrs
