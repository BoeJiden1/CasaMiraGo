
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from core.serializers.registration import RegistrationSerializer
from core.services.registration import register_resident
from core.models import HouseholdOwnership


class RegistrationView(APIView):

    def post(self, request):

        serializer = RegistrationSerializer(data=request.data)

        if serializer.is_valid():

            resident = register_resident(serializer.validated_data)

            ownership = HouseholdOwnership.objects.get(
                household=resident.household,
                person=resident.person,
            )

            return Response(
                {
                    "message": "Homeowner registration successful.",
                    "resident": {
                        "id": resident.id,
                        "email": resident.user.email,
                        "full_name": resident.full_name,
                        "phone_number": resident.phone_number,
                        "resident_type": resident.resident_type,
                        "verification_status": resident.verification_status,
                    },
                    "household": {
                        "id": resident.household.id,
                        "household_number": resident.household.household_number,
                        "phase": resident.household.phase,
                        "block": resident.household.block,
                        "lot": resident.household.lot,
                    },
                    "ownership": {
                        "id": ownership.id,
                        "ownership_type": ownership.ownership_type,
                        "verification_status": ownership.verification_status,
                    }
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
