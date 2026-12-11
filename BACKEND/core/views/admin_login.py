
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status

from core.serializers.admin_login import AdminLoginSerializer


class AdminLoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = AdminLoginSerializer(
            data=request.data,
            context={"request": request},
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "message": "Admin login successful.",
                **serializer.validated_data,
            },
            status=status.HTTP_200_OK,
        )
