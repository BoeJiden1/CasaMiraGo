
from django.db import models

from .resident import ResidentProfile


class RepresentativeApplication(models.Model):

    APPLICATION_STATUS = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    representative = models.OneToOneField(
        ResidentProfile,
        on_delete=models.PROTECT,
        related_name="representative_application",
    )

    # Claimed homeowner information
    homeowner_first_name = models.CharField(max_length=100)

    homeowner_middle_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
    )

    homeowner_last_name = models.CharField(max_length=100)

    homeowner_suffix = models.CharField(
        max_length=20,
        blank=True,
        null=True,
    )

    homeowner_date_of_birth = models.DateField(
        null=True,
        blank=True,
    )

    homeowner_gender = models.CharField(
        max_length=20,
        choices=[
            ("MALE", "Male"),
            ("FEMALE", "Female"),
            ("PREFER_NOT_TO_SAY", "Prefer not to say"),
        ],
        null=True,
        blank=True,
    )

    homeowner_phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
    )

    relationship_to_homeowner = models.CharField(max_length=50)

    # Set by Superadmin after physical verification
    verified_homeowner = models.ForeignKey(
        "core.Person",
        on_delete=models.PROTECT,
        related_name="verified_representative_applications",
        null=True,
        blank=True,
    )

    verified_household = models.ForeignKey(
        "core.Household",
        on_delete=models.PROTECT,
        related_name="representative_applications",
        null=True,
        blank=True,
    )

    application_status = models.CharField(
        max_length=20,
        choices=APPLICATION_STATUS,
        default="PENDING",
    )

    admin_remarks = models.TextField(
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return (
            f"Representative Application - "
            f"{self.representative.full_name}"
        )
