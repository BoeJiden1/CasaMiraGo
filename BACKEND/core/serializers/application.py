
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

    def validate(self, attrs):

        if (
            attrs["verification_status"] == "REJECTED"
            and not attrs.get("admin_remarks", "").strip()
        ):
            raise serializers.ValidationError({
                "admin_remarks": (
                    "Please provide a reason for rejecting this application."
                )
            })

        return attrs

    def validate_admin_remarks(self, value):
        return value.strip()
