
from django.db import models
from core.utils import uppercase_fields


class Household(models.Model):

    household_number = models.CharField(
        max_length=50,
        unique=True
    )

    address = models.TextField()

    phase = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    block = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    lot = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.household_number

    def save(self, *args, **kwargs):
        uppercase_fields(
            self,
            [
                "household_number",
                "address",
                "phase",
                "block",
                "lot",
            ]
        )

        super().save(*args, **kwargs)
