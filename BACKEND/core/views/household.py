
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status

from django.shortcuts import get_object_or_404
from django.db.models import Prefetch

from core.models import (
    Household,
    HouseholdOwnership,
)

from core.permissions import IsSuperAdmin

from core.serializers.household import (
    HouseholdSerializer,
    HouseholdOwnershipLookupResponseSerializer,
)


# ==========================================
# PUBLIC HOUSEHOLD LIST
# ==========================================

class HouseholdListView(generics.ListAPIView):

    queryset = Household.objects.all().order_by(
        "phase",
        "block",
        "lot",
    )

    serializer_class = HouseholdSerializer
    permission_classes = [AllowAny]


# ==========================================
# ADMIN HOUSEHOLD OWNERSHIP LOOKUP
# ==========================================

class AdminHouseholdOwnershipLookupView(APIView):

    permission_classes = [IsSuperAdmin]

    def get(self, request, household_id):

        ownership_records = (
            HouseholdOwnership.objects
            .select_related(
                "person",
                "person__resident_profile",
                "person__resident_profile__user",
            )
            .order_by("created_at")
        )

        household = get_object_or_404(
            Household.objects.prefetch_related(
                Prefetch(
                    "ownership_records",
                    queryset=ownership_records,
                )
            ),
            id=household_id,
        )

        records = list(household.ownership_records.all())

        serializer = HouseholdOwnershipLookupResponseSerializer(
            household
        )

        return Response(
            {
                "message": "Household ownership records retrieved successfully.",
                "household": serializer.data,
                "ownership_summary": {
                    "total_records": len(records),

                    "approved_records": sum(
                        record.verification_status == "APPROVED"
                        for record in records
                    ),

                    "pending_records": sum(
                        record.verification_status == "PENDING"
                        for record in records
                    ),

                    "rejected_records": sum(
                        record.verification_status == "REJECTED"
                        for record in records
                    ),

                    "approved_owners": sum(
                        record.ownership_type == "OWNER"
                        and record.verification_status == "APPROVED"
                        for record in records
                    ),
                },
            },
            status=status.HTTP_200_OK,
        )
