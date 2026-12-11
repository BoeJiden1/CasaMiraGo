
from rest_framework import generics
from rest_framework.permissions import AllowAny

from core.models import Household
from core.serializers.household import HouseholdSerializer


class HouseholdListView(generics.ListAPIView):

    queryset = Household.objects.all().order_by(
        "phase",
        "block",
        "lot",
    )

    serializer_class = HouseholdSerializer
    permission_classes = [AllowAny]
