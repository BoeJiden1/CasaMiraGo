
from django.contrib.auth.models import User
from django.db import transaction
from rest_framework.exceptions import ValidationError

from core.models import (
    Person,
    ResidentProfile,
    HouseholdOwnership,
    RepresentativeApplication,
)


@transaction.atomic
def register_resident(validated_data):

    registration_type = validated_data.get(
        "registration_type",
        "HOMEOWNER",
    )

    email = validated_data["email"].lower()
    password = validated_data["password"]

    # ==========================================
    # CREATE APPLICANT PERSON
    # ==========================================

    person = Person.objects.create(
        first_name=validated_data["first_name"],
        middle_name=validated_data.get("middle_name") or None,
        last_name=validated_data["last_name"],
        suffix=validated_data.get("suffix") or None,
        date_of_birth=validated_data["date_of_birth"],
        gender=validated_data["gender"],
    )

    # ==========================================
    # CREATE USER ACCOUNT
    # ==========================================

    user = User.objects.create_user(
        username=email,
        email=email,
        password=password,
    )

    # ==========================================
    # HOMEOWNER REGISTRATION
    # ==========================================

    if registration_type == "HOMEOWNER":

        household = validated_data["household"]

        # Lock household to prevent simultaneous
        # registrations from creating multiple owners.
        from core.models import Household

        household = Household.objects.select_for_update().get(
            pk=household.pk
        )

        existing_owner = HouseholdOwnership.objects.filter(
            household=household,
            ownership_type="OWNER",
        ).first()

        if existing_owner:
            raise ValidationError({
                "household": (
                    "This household already has a registered owner. "
                    "Please contact the administrator."
                )
            })

        resident = ResidentProfile.objects.create(
            user=user,
            person=person,
            phone_number=validated_data["phone_number"],
            household=household,
            resident_type="HOMEOWNER",
            verification_status="PENDING",
        )

        HouseholdOwnership.objects.create(
            household=household,
            person=person,
            ownership_type="OWNER",
            verification_status="PENDING",
        )

        return resident

    # ==========================================
    # REPRESENTATIVE REGISTRATION
    # ==========================================

    elif registration_type == "REPRESENTATIVE":

        relationship = validated_data[
            "relationship_to_homeowner"
        ]

        representative = ResidentProfile.objects.create(
            user=user,
            person=person,
            phone_number=validated_data["phone_number"],
            household=None,
            resident_type="REPRESENTATIVE",
            relationship_to_homeowner=relationship,
            verification_status="PENDING",
        )

        RepresentativeApplication.objects.create(
            representative=representative,

            homeowner_first_name=validated_data[
                "homeowner_first_name"
            ],

            homeowner_middle_name=(
                validated_data.get("homeowner_middle_name") or None
            ),

            homeowner_last_name=validated_data[
                "homeowner_last_name"
            ],

            homeowner_suffix=(
                validated_data.get("homeowner_suffix") or None
            ),

            homeowner_date_of_birth=validated_data.get(
                "homeowner_date_of_birth"
            ),

            homeowner_gender=validated_data.get(
                "homeowner_gender"
            ),

            homeowner_phone_number=(
                validated_data.get("homeowner_phone_number") or None
            ),

            relationship_to_homeowner=relationship,

            application_status="PENDING",
        )

        return representative

    raise ValidationError("Invalid registration type.")
