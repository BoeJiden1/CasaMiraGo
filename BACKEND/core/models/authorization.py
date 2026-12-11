
from django.db import models
from .household import Household
from .resident import ResidentProfile
from .person import Person
from core.utils import uppercase_fields


class HouseholdAuthorization(models.Model):

    AUTHORIZATION_STATUS = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    # Related household
    household = models.ForeignKey(
        Household,
        on_delete=models.PROTECT,
        related_name="authorizations"
    )

    # Person requesting authorization
    representative = models.ForeignKey(
        ResidentProfile,
        on_delete=models.PROTECT,
        related_name="authorization_requests"
    )

    # Homeowner being represented
    homeowner = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name="representative_authorizations"
    )

    relationship_to_homeowner = models.CharField(
        max_length=50
    )

    authorization_status = models.CharField(
        max_length=20,
        choices=AUTHORIZATION_STATUS,
        default="PENDING"
    )

    admin_remarks = models.TextField(
        blank=True,
        null=True
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return (
            f"{self.representative.full_name} "
            f"representing {self.homeowner.full_name}"
        )

    def save(self, *args, **kwargs):
        uppercase_fields(
            self,
            [
                "relationship_to_homeowner",
                "authorization_status",
                "admin_remarks",
            ]
        )

        super().save(*args, **kwargs)
