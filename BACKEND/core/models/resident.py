
from django.db import models
from django.contrib.auth.models import User
from .household import Household
from .person import Person
from core.utils import uppercase_fields


class ResidentProfile(models.Model):

    RESIDENT_TYPES = [
        ("HOMEOWNER", "Homeowner"),
        ("HOUSEHOLD_MEMBER", "Household Member"),
        ("REPRESENTATIVE", "Authorized Representative"),
        ("TENANT", "Tenant"),
    ]

    VERIFICATION_STATUS = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    # Account information
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="resident_profile"
    )

    person = models.OneToOneField(
        Person,
        on_delete=models.PROTECT,
        related_name="resident_profile"
    )

    phone_number = models.CharField(max_length=20)

    # Household information
    household = models.ForeignKey(
        Household,
        on_delete=models.PROTECT,
        related_name="residents",
        null=True,
        blank=True
    )

    resident_type = models.CharField(
        max_length=30,
        choices=RESIDENT_TYPES
    )

    relationship_to_homeowner = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    # Verification information
    verification_status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS,
        default="PENDING"
    )

    admin_remarks = models.TextField(
        blank=True,
        null=True,
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    @property
    def full_name(self):
        return self.person.full_name

    def __str__(self):
        return self.full_name

    def save(self, *args, **kwargs):
        uppercase_fields(
            self,
            [
                "phone_number",
                "resident_type",
                "relationship_to_homeowner",
                "verification_status",
                "admin_remarks",
            ]
        )
        super().save(*args, **kwargs)