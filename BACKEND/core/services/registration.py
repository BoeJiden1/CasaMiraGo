
from django.contrib.auth.models import User
from django.db import transaction

from core.models import (
    Person,
    ResidentProfile,
    HouseholdOwnership,
)


@transaction.atomic
def register_resident(validated_data):

    email = validated_data["email"].lower()
    password = validated_data["password"]
    household = validated_data["household"]

    # Create personal information
    person = Person.objects.create(
        first_name=validated_data["first_name"],
        middle_name=validated_data.get("middle_name") or None,
        last_name=validated_data["last_name"],
        suffix=validated_data.get("suffix") or None,
        date_of_birth=validated_data["date_of_birth"],
        gender=validated_data["gender"],
    )

    # Create login account
    user = User.objects.create_user(
        username=email,
        email=email,
        password=password,
    )

    # Create homeowner profile
    resident = ResidentProfile.objects.create(
        user=user,
        person=person,
        phone_number=validated_data["phone_number"],
        household=household,
        resident_type="HOMEOWNER",
        verification_status="PENDING",
    )

    # Create pending ownership request
    ownership = HouseholdOwnership.objects.create(
        household=household,
        person=person,
        ownership_type="OWNER",
        verification_status="PENDING",
    )

    return resident
