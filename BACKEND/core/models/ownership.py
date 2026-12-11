
from django.db import models
from .household import Household
from .person import Person
from core.utils import uppercase_fields


class HouseholdOwnership(models.Model):

    OWNERSHIP_TYPES = [
        ("OWNER", "Owner"),
        ("CO_OWNER", "Co-owner"),
    ]

    VERIFICATION_STATUS = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    # Property information
    household = models.ForeignKey(
        Household,
        on_delete=models.PROTECT,
        related_name="ownership_records"
    )

    # Actual property owner
    person = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name="ownership_records"
    )

    ownership_type = models.CharField(
        max_length=20,
        choices=OWNERSHIP_TYPES
    )

    verification_status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS,
        default="PENDING"
    )

    admin_remarks = models.TextField(
        blank=True,
        null=True
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["household", "person"],
                name="unique_household_person_ownership"
            )
        ]

    def __str__(self):
        return f"{self.person.full_name} - {self.household.household_number}"

    def save(self, *args, **kwargs):
        uppercase_fields(
            self,
            [
                "ownership_type",
                "verification_status",
                "admin_remarks",
            ]
        )

        super().save(*args, **kwargs)
