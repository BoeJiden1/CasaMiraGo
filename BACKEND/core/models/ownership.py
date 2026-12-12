
from django.db import models
from django.db.models import Q

from .household import Household
from .person import Person


class HouseholdOwnership(models.Model):

    OWNERSHIP_TYPES = [
        ("OWNER", "Owner"),
    ]

    VERIFICATION_STATUS = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    household = models.ForeignKey(
        Household,
        on_delete=models.PROTECT,
        related_name="ownership_records",
    )

    person = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name="ownership_records",
    )

    ownership_type = models.CharField(
        max_length=20,
        choices=OWNERSHIP_TYPES,
        default="OWNER",
    )

    verification_status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS,
        default="PENDING",
    )

    admin_remarks = models.TextField(
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["household"],
                condition=Q(ownership_type="OWNER"),
                name="unique_owner_per_household",
            ),
            models.UniqueConstraint(
                fields=["household", "person"],
                name="unique_household_person_ownership",
            ),
        ]

    def __str__(self):
        return f"{self.person.full_name} - {self.household.household_number}"
