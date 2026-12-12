
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from core.serializers.login import EmailLoginSerializer


class LoginView(APIView):

    def post(self, request):

        serializer = EmailLoginSerializer(
            data=request.data,
            context={"request": request},
        )

        if serializer.is_valid():

            return Response(
                {
                    "message": "Login successful.",
                    **serializer.validated_data,
                },
                status=status.HTTP_200_OK,
            )

        return Response(
            serializer.errors,
            status=status.HTTP_401_UNAUTHORIZED,
        )
