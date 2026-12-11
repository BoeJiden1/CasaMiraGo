
from django.contrib.auth import authenticate

from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken


class EmailLoginSerializer(serializers.Serializer):

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
    )

    def validate(self, attrs):

        email = attrs["email"].lower()
        password = attrs["password"]

        user = authenticate(
            request=self.context.get("request"),
            username=email,
            password=password,
        )

        if user is None:
            raise serializers.ValidationError({
                "error": "Invalid email or password."
            })

        if not hasattr(user, "resident_profile"):
            raise serializers.ValidationError({
                "error": "This account is not registered as a resident."
            })

        resident = user.resident_profile

        refresh = RefreshToken.for_user(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "resident": {
                "id": resident.id,
                "email": user.email,
                "full_name": resident.full_name,
                "resident_type": resident.resident_type,
                "verification_status": resident.verification_status,
            }
        }
