
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from core.serializers.registration import RegistrationSerializer
from core.services.registration import register_resident

from core.models import (
    HouseholdOwnership,
    RepresentativeApplication,
)


class RegistrationView(APIView):

    @transaction.atomic
    def post(self, request):

        serializer = RegistrationSerializer(data=request.data)

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        validated_data = serializer.validated_data

        resident = register_resident(validated_data)

        registration_type = resident.resident_type

        response_data = {
            "resident": {
                "id": resident.id,
                "email": resident.user.email,
                "full_name": resident.full_name,
                "phone_number": resident.phone_number,
                "resident_type": resident.resident_type,
                "verification_status": resident.verification_status,
            },
            "household": None,
        }

        if registration_type == "HOMEOWNER":

            ownership = HouseholdOwnership.objects.filter(
                household=resident.household,
                person=resident.person,
            ).first()

            if ownership is None:
                return Response(
                    {
                        "error": (
                            "Homeowner registration was incomplete. "
                            "Please contact the administrator."
                        )
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

            response_data["household"] = {
                "id": resident.household.id,
                "household_number": resident.household.household_number,
                "address": resident.household.address,
                "phase": resident.household.phase,
                "block": resident.household.block,
                "lot": resident.household.lot,
            }

            response_data["ownership"] = {
                "id": ownership.id,
                "ownership_type": ownership.ownership_type,
                "verification_status": ownership.verification_status,
            }

            message = "Homeowner registration successful."

        elif registration_type == "REPRESENTATIVE":

            application = RepresentativeApplication.objects.filter(
                representative=resident,
            ).first()

            if application is None:
                return Response(
                    {
                        "error": (
                            "Representative registration was incomplete. "
                            "Please contact the administrator."
                        )
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

            response_data["representative_application"] = {
                "id": application.id,
                "application_status": application.application_status,
                "relationship_to_homeowner": (
                    application.relationship_to_homeowner
                ),
                "homeowner_claim": {
                    "first_name": application.homeowner_first_name,
                    "middle_name": application.homeowner_middle_name,
                    "last_name": application.homeowner_last_name,
                    "suffix": application.homeowner_suffix,
                    "date_of_birth": application.homeowner_date_of_birth,
                    "gender": application.homeowner_gender,
                    "phone_number": application.homeowner_phone_number,
                },
                "verified_homeowner": None,
                "verified_household": None,
            }

            message = (
                "Authorized representative registration successful. "
                "Please log in to upload your verification documents."
            )

        else:
            return Response(
                {"error": "Unsupported resident registration type."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "message": message,
                **response_data,
            },
            status=status.HTTP_201_CREATED,
        )
