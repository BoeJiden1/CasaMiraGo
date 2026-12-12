
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from core.models import ResidentProfile, Household
from core.permissions import IsSuperAdmin


class AdminDashboardStatsView(APIView):

    permission_classes = [IsSuperAdmin]

    def get(self, request):

        total_residents = ResidentProfile.objects.count()

        pending_applications = ResidentProfile.objects.filter(
            verification_status="PENDING"
        ).count()

        approved_residents = ResidentProfile.objects.filter(
            verification_status="APPROVED"
        ).count()

        total_households = Household.objects.count()

        return Response(
            {
                "total_residents": total_residents,
                "pending_applications": pending_applications,
                "approved_residents": approved_residents,
                "total_households": total_households,
            },
            status=status.HTTP_200_OK,
        )
