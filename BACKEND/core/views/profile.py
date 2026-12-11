
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from core.models import HouseholdOwnership


class ResidentProfileView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        # Get authenticated resident
        if not hasattr(request.user, "resident_profile"):
            return Response(
                {"error": "Resident profile not found."},
                status=status.HTTP_403_FORBIDDEN,
            )

        resident = request.user.resident_profile

        # Get household information
        household_data = None

        if resident.household:

            household = resident.household

            household_data = {
                "id": household.id,
                "household_number": household.household_number,
                "phase": household.phase,
                "block": household.block,
                "lot": household.lot,
            }

        # Get ownership information
        ownership_data = None

        if (
            resident.resident_type == "HOMEOWNER"
            and resident.household
        ):

            ownership = HouseholdOwnership.objects.filter(
                household=resident.household,
                person=resident.person,
            ).first()

            if ownership:

                ownership_data = {
                    "id": ownership.id,
                    "ownership_type": ownership.ownership_type,
                    "verification_status": ownership.verification_status,
                    "admin_remarks": ownership.admin_remarks,
                }

        return Response(
            {
                "message": "Profile retrieved successfully.",

                "resident": {
                    "id": resident.id,
                    "email": request.user.email,
                    "full_name": resident.full_name,
                    "phone_number": resident.phone_number,
                    "resident_type": resident.resident_type,
                    "relationship_to_homeowner": (
                        resident.relationship_to_homeowner
                    ),
                    "verification_status": resident.verification_status,
                    "admin_remarks": resident.admin_remarks,
                },

                "household": household_data,

                "ownership": ownership_data,
            },
            status=status.HTTP_200_OK,
        )
