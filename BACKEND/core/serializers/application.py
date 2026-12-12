
from rest_framework import serializers


class AdminApplicationReviewSerializer(serializers.Serializer):

    verification_status = serializers.ChoiceField(
        choices=[
            ("APPROVED", "Approved"),
            ("REJECTED", "Rejected"),
        ]
    )

    admin_remarks = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=2000,
    )

    verified_homeowner_id = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
    )

    verified_household_id = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
    )

    def validate_admin_remarks(self, value):
        return value.strip()

    def validate(self, attrs):

        decision = attrs["verification_status"]

        if (
            decision == "REJECTED"
            and not attrs.get("admin_remarks", "").strip()
        ):
            raise serializers.ValidationError({
                "admin_remarks": (
                    "Please provide a reason for rejecting this application."
                )
            })

        if decision == "REJECTED" and (
            attrs.get("verified_homeowner_id") is not None
            or attrs.get("verified_household_id") is not None
        ):
            raise serializers.ValidationError({
                "detail": (
                    "Homeowner and household selections are only "
                    "allowed when approving an application."
                )
            })

        return attrs
