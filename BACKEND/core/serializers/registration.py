
from datetime import date

from django.contrib.auth.models import User

from rest_framework import serializers

from core.models import Person, Household


class RegistrationSerializer(serializers.Serializer):

    # ==========================================
    # REGISTRATION TYPE
    # ==========================================

    registration_type = serializers.ChoiceField(
        choices=[
            ("HOMEOWNER", "Homeowner"),
            ("REPRESENTATIVE", "Authorized Representative"),
        ],
        default="HOMEOWNER",
    )

    # ==========================================
    # APPLICANT INFORMATION
    # ==========================================

    first_name = serializers.CharField(max_length=100)
    middle_name = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )
    last_name = serializers.CharField(max_length=100)
    suffix = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
    )
    date_of_birth = serializers.DateField()
    gender = serializers.ChoiceField(
        choices=Person.GENDER_CHOICES
    )
    phone_number = serializers.CharField(max_length=20)

    # ==========================================
    # CLAIMED HOMEOWNER INFORMATION
    # ==========================================

    homeowner_first_name = serializers.CharField(
        max_length=100,
        required=False,
    )

    homeowner_middle_name = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )

    homeowner_last_name = serializers.CharField(
        max_length=100,
        required=False,
    )

    homeowner_suffix = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
    )

    homeowner_date_of_birth = serializers.DateField(
        required=False,
        allow_null=True,
    )

    homeowner_gender = serializers.ChoiceField(
        choices=Person.GENDER_CHOICES,
        required=False,
        allow_null=True,
    )

    homeowner_phone_number = serializers.CharField(
        max_length=20,
        required=False,
        allow_blank=True,
        allow_null=True,
    )

    relationship_to_homeowner = serializers.CharField(
        max_length=50,
        required=False,
    )

    # ==========================================
    # ACCOUNT INFORMATION
    # ==========================================

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    confirm_password = serializers.CharField(
        write_only=True,
    )

    # ==========================================
    # HOUSEHOLD
    # ==========================================

    household = serializers.PrimaryKeyRelatedField(
        queryset=Household.objects.all(),
        required=False,
    )

    # ==========================================
    # EMAIL VALIDATION
    # ==========================================

    def validate_email(self, value):

        value = value.strip().lower()

        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return value

    # ==========================================
    # DATE VALIDATION
    # ==========================================

    def validate_date_of_birth(self, value):

        if value >= date.today():
            raise serializers.ValidationError(
                "Date of birth must be in the past."
            )

        return value

    def validate_homeowner_date_of_birth(self, value):

        if value and value >= date.today():
            raise serializers.ValidationError(
                "Homeowner date of birth must be in the past."
            )

        return value

    # ==========================================
    # MAIN VALIDATION
    # ==========================================

    def validate(self, attrs):

        # Password confirmation
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        registration_type = attrs.get(
            "registration_type",
            "HOMEOWNER",
        )

        # ======================================
        # NORMALIZE TEXT
        # ======================================

        uppercase_fields = [
            "first_name",
            "middle_name",
            "last_name",
            "suffix",
            "homeowner_first_name",
            "homeowner_middle_name",
            "homeowner_last_name",
            "homeowner_suffix",
            "relationship_to_homeowner",
        ]

        for field in uppercase_fields:

            if attrs.get(field):
                attrs[field] = attrs[field].strip().upper()

        # Required applicant names
        for field in ["first_name", "last_name"]:

            if not attrs.get(field):
                raise serializers.ValidationError({
                    field: "This field cannot be blank."
                })

        if not attrs.get("phone_number", "").strip():
            raise serializers.ValidationError({
                "phone_number": "Phone number is required."
            })

        # ======================================
        # HOMEOWNER REGISTRATION
        # ======================================

        if registration_type == "HOMEOWNER":

            if not attrs.get("household"):
                raise serializers.ValidationError({
                    "household": "Household is required."
                })

            representative_only_fields = [
                "homeowner_first_name",
                "homeowner_middle_name",
                "homeowner_last_name",
                "homeowner_suffix",
                "homeowner_date_of_birth",
                "homeowner_gender",
                "homeowner_phone_number",
                "relationship_to_homeowner",
            ]

            for field in representative_only_fields:

                if attrs.get(field):
                    raise serializers.ValidationError({
                        field: (
                            "This field is only for "
                            "representative registration."
                        )
                    })

        # ======================================
        # REPRESENTATIVE REGISTRATION
        # ======================================

        elif registration_type == "REPRESENTATIVE":

            if attrs.get("household"):
                raise serializers.ValidationError({
                    "household": (
                        "Household assignment will be "
                        "handled by the Superadmin."
                    )
                })

            required_homeowner_fields = [
                "homeowner_first_name",
                "homeowner_last_name",
                "relationship_to_homeowner",
            ]

            for field in required_homeowner_fields:

                if not attrs.get(field):
                    raise serializers.ValidationError({
                        field: "This field is required."
                    })

        return attrs
